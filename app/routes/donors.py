from flask import Blueprint, g, jsonify, request
from sqlalchemy import func

from .. import exports
from ..extensions import db
from ..locations import closeness
from ..models import BloodRequest, DonorResponse, HospitalProfile
from ..utils import (DONOR_COMPATIBILITY, RESPONSE_STATUSES, URGENCY_RANK, ApiError, clean_str,
                     donor_matches_request, json_body, notify, role_required, valid_bool,
                     valid_choice, valid_city, valid_date, valid_phone, valid_region)

bp = Blueprint("donors", __name__, url_prefix="/api/donors")


@bp.get("/me")
@role_required("donor")
def get_me():
    return jsonify(g.current_user.donor_profile.to_dict())


@bp.get("/me/form")
@role_required("donor")
def print_form():
    """Printable PDF copy of the donor's submitted form (add ?download=1 to force a download)."""
    body = exports.donor_form_pdf(g.current_user.donor_profile)
    return exports.download(body, "application/pdf", "bloodlink-donor-form.pdf",
                            inline=request.args.get("download") != "1")


@bp.put("/me")
@role_required("donor")
def update_me():
    data = json_body(request)
    donor = g.current_user.donor_profile
    # Only these fields are editable (blood type and name are fixed in the MVP)
    if "phone" in data:
        donor.phone = valid_phone(data)
    old_place = (donor.region, donor.city)
    if "region" in data or "city" in data:
        # validated as a pair, so the town always belongs to the region
        region = valid_region({"region": data.get("region", donor.region)})
        donor.city = valid_city({"city": data.get("city", donor.city)}, region)
        donor.region = region
    if "area" in data:
        donor.area = clean_str(data, "area", required=False, max_len=80)
    elif old_place != (donor.region, donor.city):
        donor.area = None  # the old area belongs to the old town
    if "gps_address" in data:
        donor.gps_address = clean_str(data, "gps_address", required=False, max_len=30)
    if "is_available" in data:
        donor.is_available = valid_bool(data, "is_available")
    if "last_donation_date" in data:
        donor.last_donation_date = valid_date(data, "last_donation_date")
    db.session.commit()
    return jsonify(donor.to_dict())


@bp.get("/requests")
@role_required("donor")
def matching_requests():
    donor = g.current_user.donor_profile
    if not donor.is_available:
        return jsonify([])

    rows = (
        BloodRequest.query.join(HospitalProfile)
        .filter(
            BloodRequest.status == "open",
            BloodRequest.blood_type.in_(DONOR_COMPATIBILITY[donor.blood_type]),
            func.lower(HospitalProfile.region) == donor.region.strip().lower(),
        )
        .order_by(BloodRequest.created_at.desc(), BloodRequest.id.desc())
        .all()
    )
    here = (donor.region, donor.city, donor.area)
    # nearest in the location tree first, then critical -> normal; the stable sort keeps newest first
    rows.sort(key=lambda r: (
        -closeness(here, (r.hospital.region, r.hospital.city, r.hospital.area)),
        URGENCY_RANK.get(r.urgency, 9),
    ))
    responses = {r.request_id: r.status for r in DonorResponse.query.filter_by(donor_id=donor.id)}
    out = []
    for req in rows:
        item = req.to_dict()
        item["my_response"] = responses.get(req.id)
        item["has_responded"] = req.id in responses
        out.append(item)
    return jsonify(out)


@bp.post("/requests/<int:request_id>/respond")
@role_required("donor")
def respond(request_id):
    data = json_body(request)
    status = valid_choice(data, "status", RESPONSE_STATUSES, lower=True)
    donor = g.current_user.donor_profile

    blood_request = db.session.get(BloodRequest, request_id)
    # Treat requests that don't match this donor as not found
    if blood_request is None or not donor_matches_request(donor, blood_request):
        raise ApiError("Blood request not found", 404)
    if blood_request.status != "open":
        raise ApiError("This request is no longer open", 409)

    existing = DonorResponse.query.filter_by(request_id=request_id, donor_id=donor.id).first()
    if existing:
        newly_accepted = status == "accepted" and existing.status != "accepted"
        existing.status = status
        response = existing
    else:
        newly_accepted = status == "accepted"
        response = DonorResponse(request_id=request_id, donor_id=donor.id, status=status)
        db.session.add(response)

    if newly_accepted:
        notify(
            blood_request.hospital.user_id,
            f"{donor.full_name} ({donor.blood_type}) accepted your {blood_request.blood_type} "
            f"blood request #{blood_request.id}. Contact: {donor.phone}",
        )
    db.session.commit()
    return jsonify({"request_id": request_id, "status": response.status}), 200 if existing else 201


@bp.get("/history")
@role_required("donor")
def history():
    donor = g.current_user.donor_profile
    rows = (
        DonorResponse.query.filter_by(donor_id=donor.id)
        .order_by(DonorResponse.created_at.desc(), DonorResponse.id.desc())
        .all()
    )
    out = []
    for r in rows:
        item = r.request.to_dict()
        item["my_response"] = r.status
        item["responded_at"] = r.created_at.isoformat()
        out.append(item)
    return jsonify(out)
