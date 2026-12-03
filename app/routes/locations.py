from flask import Blueprint, jsonify

from ..locations import TREE

bp = Blueprint("locations", __name__, url_prefix="/api/locations")


@bp.get("")
def location_tree():
    """Public: the whole Region -> City/Town -> Area tree (needed before sign-up)."""
    return jsonify(TREE.to_dict())
