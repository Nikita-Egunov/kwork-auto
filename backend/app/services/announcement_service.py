import asyncio
import json
import logging
import random
import string
from datetime import datetime, timezone

import httpx
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.announcement import Announcement
from app.models.user import User
from app.services.kwork_scraper_service import scrape_and_save_announcements


logger = logging.getLogger(__name__)


_CLEANUP_INTERVAL = 300  # 5 minutes


async def cleanup_expired_announcements_loop(session_factory):
    """Periodic task that deletes announcements whose expires_at has passed."""
    logger.info("Expired announcement cleanup task started (interval: %ds)", _CLEANUP_INTERVAL)
    while True:
        try:
            async with session_factory() as session:
                now = datetime.now(timezone.utc)
                result = await session.execute(
                    select(Announcement).where(
                        Announcement.expires_at.isnot(None),
                        Announcement.expires_at <= now,
                    )
                )
                expired = list(result.scalars().all())
                if expired:
                    ids = [a.id for a in expired]
                    logger.info("Deleting %d expired announcements: %s", len(expired), ids)
                    for a in expired:
                        await session.delete(a)
                    await session.commit()
                else:
                    logger.debug("No expired announcements found")
        except asyncio.CancelledError:
            logger.info("Expired announcement cleanup task cancelled")
            break
        except Exception:
            logger.exception("Error in expired announcement cleanup")

        await asyncio.sleep(_CLEANUP_INTERVAL)


def _generate_boundary() -> str:
    chars = string.ascii_letters + string.digits
    return "----WebKitFormBoundary" + "".join(random.choices(chars, k=16))


async def send_kwork_offer(
    project_id: str,
    title: str,
    description: str,
    price: int,
    csrf_token: str,
    rorssqihek: str = "",
) -> bool:
    if not csrf_token:
        logger.error("csrf_user_token not available — user not logged in")
        return False

    boundary = _generate_boundary()

    def _part(name: str, value: str) -> str:
        safe_value = value.replace("\r\n", "\n").replace("\r", "")
        return (
            f"--{boundary}\r\n"
            f"Content-Disposition: form-data; name=\"{name}\"\r\n\r\n"
            f"{safe_value}\r\n"
        )

    body = ""
    body += _part("wantId", project_id)
    body += _part("offerType", "custom")
    body += _part("description", description)
    body += _part("kwork_duration", "2")
    body += _part("kwork_price", str(price))
    body += _part("kwork_name", f"<div>{title}</div>")
    body += f"--{boundary}--\r\n"

    cookies = f"csrf_user_token={csrf_token}"
    if rorssqihek:
        cookies += f"; RORSSQIHEK={rorssqihek}"

    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        "content-type": f"multipart/form-data; boundary={boundary}",
        "sec-ch-ua": '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest",
        "x-csrf-token": csrf_token,
        "cookie": cookies,
        "referer": f"https://kwork.ru/new_offer?project={project_id}",
    }

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(
                "https://kwork.ru/api/offer/createoffer",
                headers=headers,
                content=body.encode("utf-8"),
                timeout=30.0,
            )
            body_text = resp.text[:1000]
            logger.info("Kwork API response [%s]: %s", resp.status_code, body_text)
            try:
                resp_json = json.loads(resp.text)
                return bool(resp_json.get("success"))
            except json.JSONDecodeError:
                logger.warning("Kwork API returned non-JSON response: %s", body_text)
                return False
        except httpx.HTTPError as exc:
            logger.error("Failed to send Kwork offer: %s", exc)
            return False


async def send_offer_action(
    session: AsyncSession,
    announcement_id: int,
    response_text: str,
    custom_price: int | None = None,
) -> tuple[bool, str]:
    announcement = await session.get(Announcement, announcement_id)
    if not announcement:
        return False, "Announcement not found"

    result = await session.execute(select(User).limit(1))
    user = result.scalar_one_or_none()
    if not user:
        return False, "User not found. Please login first."

    if not user.csrf_user_token:
        return False, "Kwork session expired. Please login again."

    # Use custom price if provided, otherwise fall back to announcement price or default
    if custom_price is not None and custom_price > 0:
        offer_price = custom_price
    else:
        price = announcement.price
        offer_price = int(price) if price and int(price) > 0 else 5000

    success = await send_kwork_offer(
        project_id=str(announcement.id),
        title=announcement.title,
        description=response_text,
        price=offer_price,
        csrf_token=user.csrf_user_token,
        rorssqihek=user.rorssiqhek or "",
    )

    return (True, "") if success else (False, "Failed to send offer to Kwork")


async def get_announcements(
    session: AsyncSession,
    *,
    skip: int = 0,
    limit: int = 100,
) -> tuple[list[Announcement], int]:
    count_query = select(func.count(Announcement.id))
    total = await session.scalar(count_query) or 0

    query = (
        select(Announcement)
        .order_by(Announcement.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await session.execute(query)
    announcements = list(result.scalars().all())
    return announcements, total


async def fetch_and_get_announcements(
    session: AsyncSession,
    *,
    page: int = 1,
    per_page: int = 10,
) -> tuple[list["Announcement"], int, int, bool]:
    logger.info("Fetching announcements for page %d (per_page: %d)", page, per_page)
    projects, total, responses_count, disable_refresh = await scrape_and_save_announcements(
        session, page_num=page, per_page=per_page,
    )
    logger.info("Received %d projects from scraper for page %d", len(projects), page)

    announcements: list[Announcement] = []
    for proj in projects:
        obj = await session.get(Announcement, proj["id"])
        if obj:
            announcements.append(obj)
        else:
            logger.warning("Project %d from scraper not found in DB", proj["id"])

    # Filter out non-pending announcements
    pending_announcements = [ann for ann in announcements if ann.status == "pending"]

    logger.info("Returning %d pending announcements for page %d (total: %d)", len(pending_announcements), page, total)
    return pending_announcements, total, responses_count, disable_refresh
