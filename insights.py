# insights.py - calculates the numbers for the home page and the statistics page
# (the template only draws them, all the maths is here)
from datetime import date, datetime
from sqlalchemy import func, or_
from extensions import db
from models import (Job, Company, JobSeeker, Application, ApplicationStatus, CompanyReview,
                    JobCategory, JobLocation, City)


def open_jobs_query():
    """jobs that are active and whose last date is not over"""
    return Job.query.filter(Job.is_active.is_(True)).filter(
        or_(Job.deadline.is_(None), Job.deadline >= date.today()))


def site_counts():
    return {
        "jobs": open_jobs_query().count(),
        "companies": Company.query.count(),
        "seekers": JobSeeker.query.count(),
        "applications": Application.query.count(),
    }


def month_start(d, back):
    """first day of the month that is `back` months before date d"""
    total = d.year * 12 + (d.month - 1) - back
    return date(total // 12, total % 12 + 1, 1)


def average(numbers):
    return sum(numbers) / len(numbers) if numbers else None


def build_statistics():
    today = date.today()

    # last 6 calendar months, oldest first. Example: Jun, Jul, Aug, Sep, Oct, Nov
    months = [month_start(today, back) for back in range(5, -1, -1)]
    month_labels = [m.strftime("%b %Y") for m in months]
    month_index = {(m.year, m.month): i for i, m in enumerate(months)}

    companies = {c.id: c for c in Company.query.all()}
    ratings = {}  # company id -> list of (month position, rating)
    for r in CompanyReview.query.all():
        pos = month_index.get((r.created_at.year, r.created_at.month))
        if pos is not None:
            ratings.setdefault(r.company_id, []).append((pos, r.rating))

    table = []
    for cid, items in ratings.items():
        all_ratings = [rating for _, rating in items]
        recent = [rating for pos, rating in items if pos >= 3]   # last 3 months
        older = [rating for pos, rating in items if pos < 3]     # 3 months before that
        change = None
        if recent and older:
            change = round(average(recent) - average(older), 2)
        table.append({
            "id": cid,
            "name": companies[cid].name,
            "industry": companies[cid].industry.name,
            "average": round(average(all_ratings), 2),
            "reviews": len(all_ratings),
            "change": change,
        })

    top_rated = sorted(table, key=lambda row: (-row["average"], -row["reviews"]))[:8]

    with_change = [row for row in table if row["change"] is not None]
    rising = sorted([row for row in with_change if row["change"] >= 0.15], key=lambda row: -row["change"])[:5]
    falling = sorted([row for row in with_change if row["change"] < 0], key=lambda row: row["change"])[:3]

    # line chart: monthly average rating of the companies that are going up (or the top rated if none)
    trend_companies = rising[:4] or top_rated[:4]
    trend = []
    for row in trend_companies:
        points = []
        for pos in range(6):
            values = [rating for p, rating in ratings[row["id"]] if p == pos]
            points.append(round(average(values), 2) if values else None)
        trend.append({"name": row["name"], "data": points})

    categories = db.session.query(JobCategory.name, func.count(Job.id)).outerjoin(
        Job, Job.category_id == JobCategory.id).group_by(JobCategory.id, JobCategory.name).order_by(JobCategory.id).all()
    statuses = db.session.query(ApplicationStatus.name, func.count(Application.id)).outerjoin(
        Application, Application.status_id == ApplicationStatus.id).group_by(
        ApplicationStatus.id, ApplicationStatus.name).order_by(ApplicationStatus.id).all()
    cities = db.session.query(City.name, func.count(JobLocation.id)).join(
        JobLocation, JobLocation.city_id == City.id).group_by(City.id, City.name).order_by(
        func.count(JobLocation.id).desc()).limit(8).all()

    return {
        "counts": site_counts(),
        "top_rated": top_rated,
        "rising": rising,
        "falling": falling,
        # this part goes to javascript (Chart.js) as json
        "chart": {
            "top_rated": {"labels": [r["name"] for r in top_rated], "data": [r["average"] for r in top_rated]},
            "trend": {"labels": month_labels, "series": trend},
            "categories": {"labels": [n for n, c in categories if c], "data": [c for n, c in categories if c]},
            "statuses": {"labels": [n for n, c in statuses], "data": [c for n, c in statuses]},
            "cities": {"labels": [n for n, c in cities], "data": [c for n, c in cities]},
        },
    }
