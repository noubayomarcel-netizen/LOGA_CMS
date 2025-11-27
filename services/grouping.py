"""
LOGA CMS - Grouping service (services/grouping.py)
Handles athlete grouping by sport, weight, and level.
Supports auto-balancing of groups for fairness.
"""

from modelsCMS.models import db, Athlete, Group, GroupMember

LEVELS_WRESTLING = [
    "white", "grey", "yellow", "orange", "green",
    "blue", "purple", "brown", "black", "bronze", "silver", "gold"
]
LEVELS_BJJ = [
    "white", "grey", "yellow", "orange", "green",
    "blue", "purple", "brown", "black"
]


def group_athletes(mode: str):
    """
    mode: 'weight', 'level', 'weight_level'
    Groups athletes by sport with ±2kg bands when weight is included.
    """
    # Clear existing groups and members
    db.session.query(GroupMember).delete()
    db.session.query(Group).delete()
    db.session.commit()

    athletes = Athlete.query.order_by(Athlete.sport, Athlete.weight_kg).all()
    by_sport = {"wrestling": [], "bjj": []}
    for a in athletes:
        if a.sport in by_sport:
            by_sport[a.sport].append(a)

    created = []

    def mk_group(sport: str, label: str, members: list[Athlete]):
        """Helper to create a group and assign members."""
        if not members:
            return
        g = Group(sport=sport, label=label)
        db.session.add(g)
        db.session.flush()
        for m in members:
            db.session.add(GroupMember(group_id=g.id, athlete_id=m.id))
        created.append(g)

    for sport, members in by_sport.items():
        if not members:
            continue

        if mode == "level":
            # Group athletes by belt/level
            buckets = {}
            for m in members:
                lvl = getattr(m, "level", None)
                if lvl:
                    buckets.setdefault(lvl, []).append(m)
            for lvl, ms in buckets.items():
                mk_group(sport, f"{sport.capitalize()} {lvl}", ms)

        elif mode in ("weight", "weight_level"):
            # Group athletes by ±2kg bands
            i = 0
            n = len(members)
            while i < n:
                base = members[i]
                band = [base]
                j = i + 1
                while j < n and abs(members[j].weight_kg - base.weight_kg) <= 2.0:
                    band.append(members[j])
                    j += 1

                if mode == "weight":
                    mk_group(sport, f"{sport.capitalize()} {base.weight_kg:.1f}kg ±2", band)
                else:
                    # Further split by level within weight bands
                    buckets = {}
                    for b in band:
                        lvl = getattr(b, "level", None)
                        if lvl:
                            buckets.setdefault(lvl, []).append(b)
                    for lvl, ms in buckets.items():
                        mk_group(sport, f"{sport.capitalize()} {lvl} {base.weight_kg:.1f}kg ±2", ms)

                i = j
        else:
            raise ValueError("Unknown grouping mode")

    db.session.commit()
    return created


def auto_balance_groups():
    """
    Auto-balance groups for fairness.
    Simple round-robin assignment of athletes across existing groups.
    """
    groups = Group.query.order_by(Group.id).all()
    athletes = Athlete.query.order_by(Athlete.id).all()

    if not groups or not athletes:
        return []

    # Clear existing memberships
    db.session.query(GroupMember).delete()
    db.session.commit()

    balanced = []
    idx = 0
    for athlete in athletes:
        target_group = groups[idx % len(groups)]
        gm = GroupMember(group_id=target_group.id, athlete_id=athlete.id, position=idx)
        db.session.add(gm)
        balanced.append(gm)
        idx += 1

    db.session.commit()
    return balanced
