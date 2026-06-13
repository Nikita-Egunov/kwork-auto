import asyncio
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings as app_settings
from app.models.announcement import Announcement
from app.models.settings import Settings
from app.services.browser_manager import browser_manager

logger = logging.getLogger(__name__)

KWORK_PROJECTS_URL = f"{app_settings.kwork_url}/projects"


def parse_time_remaining(text: str | None) -> timedelta | None:
    """
    Parse Kwork time remaining string like "2 д. 23 ч." or "23 ч. 15 м." into a timedelta.
    Returns None if the string is empty or unparseable.
    """
    if not text:
        return None
    days = 0
    hours = 0
    minutes = 0

    d_match = re.search(r'(\d+)\s*д\.', text)
    h_match = re.search(r'(\d+)\s*ч\.', text)
    m_match = re.search(r'(\d+)\s*мин\.', text)
    if not m_match:
        m_match = re.search(r'(\d+)\s*м\.', text)

    if d_match:
        days = int(d_match.group(1))
    if h_match:
        hours = int(h_match.group(1))
    if m_match:
        minutes = int(m_match.group(1))

    if days == 0 and hours == 0 and minutes == 0:
        return None

    return timedelta(days=days, hours=hours, minutes=minutes)


async def scrape_and_save_announcements(
    session: AsyncSession,
    page_num: int = 1,
    per_page: int = 10,
) -> tuple[list[dict[str, Any]], int, int, bool]:
    # 1. Get settings
    settings_result = await session.execute(select(Settings).limit(1))
    settings_row: Settings | None = settings_result.scalar_one_or_none()

    filters = settings_row.filters if settings_row else None
    use_ai = settings_row.use_ai_to_filter if settings_row else False
    ai_creds = settings_row.text_ai_credentials if settings_row else None
    disable_refresh = not ai_creds or not ai_creds.get("api_key")

    # 2. Open browser context (must be logged in)
    try:
        context = await browser_manager.get_context()
    except RuntimeError:
        logger.error("Browser not started — user must login first")
        return [], 0, 0, True

    page = await context.new_page()
    scraped_projects: list[dict[str, Any]] = []
    responses_count: int = 0

    try:
        # Scrape only the requested page
        url = f"{KWORK_PROJECTS_URL}?a=1&page={page_num}"
        logger.info("Scraping Kwork page %d: %s", page_num, url)
        await page.goto(url, wait_until="domcontentloaded")
        try:
            await page.wait_for_selector("a[href*='/projects/']", timeout=10_000)
        except Exception:
            logger.warning("No project links found on page %d", page_num)
            return [], 0, 0, disable_refresh

        # Click all "Показать полностью" to expand truncated text
        try:
            expand_count = await page.evaluate("""
                () => {
                    const spans = document.querySelectorAll('span.kw-link-dashed');
                    let clicked = 0;
                    spans.forEach(s => {
                        if (s.innerText.includes('Показать полностью')) {
                            s.click();
                            clicked++;
                        }
                    });
                    return clicked;
                }
            """)
            logger.info("Clicked %d 'Показать полностью' elements on page %d", expand_count, page_num)
            if expand_count > 0:
                await asyncio.sleep(0.5)
        except Exception:
            logger.warning("Failed to click expand elements on page %d", page_num, exc_info=True)

        # Extract responses count
        responses_count = await page.evaluate("""
            () => {
                const el = document.querySelector('.connects-points__connects-count');
                if (!el) return 0;
                const text = el.innerText || '';
                // Text format: "Осталось 7 из 30"
                const match = text.match(/Осталось\\s*(\\d+)/);
                return match ? parseInt(match[1]) : 0;
            }
        """)
        logger.info("Responses remaining: %d", responses_count)

        projects_data = await page.evaluate("""
            () => {
                function findContainer(el) {
                    // Walk up to find a container that has BOTH price (₽) and time remaining
                    let node = el.parentElement;
                    for (let i = 0; i < 8; i++) {
                        if (!node) break;
                        if (node.innerText && node.innerText.includes('₽') && /д\.|ч\.|мин\.|м\.|остал/i.test(node.innerText)) {
                            return node;
                        }
                        node = node.parentElement;
                    }
                    // Fallback: walk up to grab a broader container
                    node = el;
                    for (let i = 0; i < 6; i++) {
                        if (node.parentElement) node = node.parentElement;
                    }
                    return node;
                }

                function extractPrices(el) {
                    const text = el.innerText || '';
                    const matches = text.match(/(\\d[\\d\\s]*)\\s*₽/g);
                    if (!matches) return [0, 0];
                    const nums = matches.map(p => parseInt(p.replace(/\\D/g, '')) || 0).filter(n => n > 0);
                    if (nums.length === 0) return [0, 0];
                    nums.sort((a,b) => a-b);
                    return [nums[0], nums[nums.length-1]];
                }

                function extractTimeRemaining(card) {
                    // Search the card's text for time patterns like "2 д. 23 ч." or "23 ч. 15 мин."
                    const text = card.innerText || '';
                    // Try with "Осталось" label first (case-insensitive)
                    const labelMatch = text.match(/Осталось[:\\s]*([^\\n]*)/i);
                    if (labelMatch) {
                        const afterLabel = labelMatch[1].trim();
                        // Match: digits + unit (д./ч./мин./м.) possibly repeated
                        const timeMatch = afterLabel.match(/(\\d+)\\s*[дч]\\.\\s*(?:\\d+\\s*(?:мин|[дчм])\\.)?/i);
                        if (timeMatch) return timeMatch[0].trim();
                        // Try minutes-only: "X мин."
                        const minMatch = afterLabel.match(/(\\d+)\\s*мин\\./i);
                        if (minMatch) return minMatch[0].trim();
                        return afterLabel.substring(0, 25);
                    }
                    // Fallback: search entire card text for time pattern
                    let timeMatch = text.match(/(\\d+)\\s*[дч]\\.\\s*(?:\\d+\\s*(?:мин|[дчм])\\.)?/i);
                    if (timeMatch) return timeMatch[0].trim();
                    timeMatch = text.match(/(\\d+)\\s*мин\\./i);
                    return timeMatch ? timeMatch[0].trim() : '';
                }

                function extractFullText(el) {
                    // After clicking "Показать полностью", there are two .d-inline divs:
                    // one truncated (in a hidden overflow container) and one full (visible).
                    // Pick the one whose offsetParent is not null (i.e. actually rendered).
                    const dInlines = el.querySelectorAll('.d-inline');
                    for (const d of dInlines) {
                        if (d.offsetParent !== null) {
                            const text = d.innerText.trim();
                            if (text.length > 20) return text;
                        }
                    }
                    // Fallback: first .d-inline (may be truncated)
                    const dInline = el.querySelector('.d-inline');
                    if (dInline) return dInline.innerText.trim();
                    // Further fallbacks
                    const descEl = el.querySelector('[class*="description"]');
                    if (descEl) return descEl.innerText.trim();
                    const clone = el.cloneNode(true);
                    clone.querySelectorAll('a[href*="/projects/"], .wants-card__price, .wants-card__description-higher-price, [class*="price"]').forEach(n => n.remove());
                    return clone.textContent.trim().replace(/\\s+/g, ' ');
                }

                const cards = document.querySelectorAll('.want-card');
                if (!cards.length) {
                    const links = document.querySelectorAll('a[href*="/projects/"]');
                    const seen = new Set();
                    const results = [];
                    links.forEach(a => {
                        const href = a.getAttribute('href') || '';
                        const match = href.match(/\\/projects\\/(\\d+)/);
                        if (!match) return;
                        const id = match[1];
                        if (seen.has(id)) return;
                        seen.add(id);

                        const container = findContainer(a);
                        const title = a.innerText.trim();
                        const text = extractFullText(container);

                     const [costLower, costHigher] = extractPrices(container);
                     const cost = {min: costLower, max: costHigher || costLower};
                     const timeRemaining = extractTimeRemaining(container);
                     results.push({id: parseInt(id), title: title, text: text, cost: cost, url: 'https://kwork.ru/projects/' + id, timeRemaining: timeRemaining});
                    });
                    return results;
                }

                return Array.from(cards).map(card => {
                    const linkEl = card.querySelector('a[href*="/projects/"]');
                    const href = linkEl ? linkEl.getAttribute('href') : '';
                    const idMatch = href.match(/\\/projects\\/(\\d+)/);
                    const id = idMatch ? parseInt(idMatch[1]) : null;
                    if (!id) return null;

                    const title = linkEl ? linkEl.innerText.trim() : '';
                    const text = extractFullText(card);

                    const [costLower, costHigher] = extractPrices(card);
                    const cost = {min: costLower, max: costHigher || costLower};
                    const timeRemaining = extractTimeRemaining(card);
                    return {id: id, title: title, text: text, cost: cost, url: 'https://kwork.ru/projects/' + id, timeRemaining: timeRemaining};
                }).filter(p => p && p.id);
            }
        """)
        scraped_projects.extend(projects_data)
        logger.info("Scraped %d projects from page %d", len(projects_data), page_num)
    finally:
        await page.close()

    if not scraped_projects:
        # If no projects were scraped, try to get existing ones from DB
        existing_announcements, total = await get_announcements_from_db(session, page_num, per_page)
        # Convert Announcement objects to dicts for return type compatibility
        existing_dicts = [{
            "id": ann.id,
            "title": ann.title,
            "text": ann.description,
            "cost": ann.price if ann.price else {"min": 0, "max": 0},
            "url": ann.url,
            "response": ann.response
        } for ann in existing_announcements]
        return existing_dicts, total, responses_count, disable_refresh

    # 3. Parse timeRemaining for all scraped projects and compute expires_at
    now = datetime.now(timezone.utc)
    for proj in scraped_projects:
        td = parse_time_remaining(proj.get("timeRemaining", ""))
        proj["expires_at"] = (now + td).replace(second=0, microsecond=0) if td else None

    # 4. Update expires_at for existing projects, collect new ones
    new_projects = []

    for proj in scraped_projects:
        existing = await session.get(Announcement, proj["id"])
        if existing:
            if existing.expires_at != proj["expires_at"]:
                existing.expires_at = proj["expires_at"]
        else:
            new_projects.append(proj)

    if new_projects or scraped_projects:
        await session.commit()
        logger.info("Updated expires_at for %d projects, found %d new", len(scraped_projects) - len(new_projects), len(new_projects))

    # 5. Apply filters only to new projects
    filtered_new = new_projects
    if not use_ai and filters and new_projects:
        filtered_new = _apply_keyword_filters(new_projects, filters)
    elif use_ai and new_projects:
        filtered_new = await _apply_ai_filters(new_projects, settings_row) if settings_row else new_projects

    logger.info("Filtered new projects: %d -> %d", len(new_projects), len(filtered_new))

    # 6. Generate AI responses for new filtered projects
    if not disable_refresh and filtered_new:
        await _generate_responses(session, filtered_new, settings_row)  # type: ignore[arg-type]

    # 7. Save new projects to DB
    for proj in filtered_new:
        cost_obj = proj["cost"]
        # Handle both old format (int) and new format (dict)
        if isinstance(cost_obj, dict):
            # For new format, save the object directly to database
            price_value = cost_obj
        else:
            # For old format, convert to object format
            price_value = {"min": cost_obj, "max": cost_obj} if isinstance(cost_obj, (int, float)) else {"min": 0, "max": 0}

        announcement = Announcement(
            id=proj["id"],
            title=proj["title"],
            description=proj["text"],
            price=price_value,
            url=proj["url"],
            response=proj.get("response"),
            status="pending",
            expires_at=proj.get("expires_at"),
        )
        await session.merge(announcement)

    if filtered_new:
        await session.commit()
        logger.info("Saved %d new announcements to DB", len(filtered_new))

    # 8. Get paginated results from DB to ensure consistent pagination
    # Use the same function that the endpoint uses for pagination
    page_items, total = await get_announcements_from_db(session, page_num, per_page)
    logger.info("Returning page %d with %d items (total in DB: %d)", page_num, len(page_items), total)

    # Convert Announcement objects to dicts for return type compatibility
    page_items_dicts = [{
        "id": item.id,
        "title": item.title,
        "text": item.description,
        "cost": item.price if item.price else {"min": 0, "max": 0},
        "url": item.url,
        "response": item.response
    } for item in page_items]

    return page_items_dicts, total, responses_count, disable_refresh

async def get_announcements_from_db(
    session: AsyncSession,
    page_num: int = 1,
    per_page: int = 10,
) -> tuple[list[Announcement], int]:
    """Get announcements from database with pagination"""
    count_query = select(func.count(Announcement.id))
    total = await session.scalar(count_query) or 0

    query = (
        select(Announcement)
        .order_by(Announcement.id.desc())
        .offset((page_num - 1) * per_page)
        .limit(per_page)
    )
    result = await session.execute(query)
    announcements = list(result.scalars().all())
    return announcements, total


def _apply_keyword_filters(
    projects: list[dict[str, Any]],
    filters: dict[str, Any],
) -> list[dict[str, Any]]:
    keywords_str = filters.get("key_words", "")
    cost = filters.get("cost")
    filtered = projects

    if keywords_str:
        keywords = [kw.strip().lower() for kw in keywords_str.split(",") if kw.strip()]
        if keywords:
            def matches_keywords(proj: dict[str, Any]) -> bool:
                text = (proj.get("title", "") + " " + proj.get("text", "")).lower()
                result = any(kw in text for kw in keywords)
                if not result:
                    logger.debug("Project %d failed keyword filter. Title: %s", proj.get("id"), proj.get("title"))
                    logger.debug("Keywords: %s. Project text: %s", keywords, text[:100] + "...")
                return result
            filtered = [p for p in filtered if matches_keywords(p)]
            logger.info("Keyword filter: %d -> %d projects", len(projects), len(filtered))

    if cost:
        cost_from = cost.get("from")
        cost_to = cost.get("to")
        logger.info("Applying cost filter. Cost range: from=%s, to=%s", cost_from, cost_to)
        logger.info("Project costs before filtering: %s", [p.get("cost") for p in filtered])
        def matches_cost(proj: dict[str, Any]) -> bool:
            cost_obj = proj.get("cost", {})
            # Handle both old format (int) and new format (dict)
            if isinstance(cost_obj, dict):
                price = cost_obj.get("min", 0)
            else:
                price = cost_obj if isinstance(cost_obj, (int, float)) else 0
            if cost_from is not None and price < cost_from:
                logger.debug("Project %d failed cost filter (too low). Price: %d, Min: %d", proj.get("id"), price, cost_from)
                return False
            if cost_to is not None and price > cost_to:
                logger.debug("Project %d failed cost filter (too high). Price: %d, Max: %d", proj.get("id"), price, cost_to)
                return False
            return True
        filtered = [p for p in filtered if matches_cost(p)]
        logger.info("Cost filter: %d -> %d projects", len(filtered), len(filtered))


    logger.info("Keyword+Cost filter: %d -> %d projects", len(projects), len(filtered))
    return filtered


async def _apply_ai_filters(
    projects: list[dict[str, Any]],
    settings_row: Settings,
) -> list[dict[str, Any]]:
    """
    Filter projects using AI-based relevance scoring.

    - Reads profile, filter_promt, score threshold from settings
    - For each project, asks AI to rate relevance 0-10
    - Keeps only projects with AI score >= threshold
    - Falls back to keeping all projects if AI is not configured
    """
    from app.services.ai_response_service import score_project_relevance

    ai_filters = settings_row.ai_filters
    if not ai_filters:
        logger.warning("AI filtering enabled but ai_filters not configured")
        return projects

    ai_creds = ai_filters.get("ai_credentials") if isinstance(ai_filters, dict) else None
    if not ai_creds:
        logger.warning("AI filtering enabled but ai_credentials not configured")
        return projects

    api_key = ai_creds.get("api_key") or ""
    provider = ai_creds.get("provider") or ""
    model = ai_creds.get("model") or ""
    avalible_providers = ai_creds.get("avalible_providers") or []

    if not api_key or not model:
        logger.warning("AI filtering skipped: missing api_key or model in ai_filters")
        return projects

    filter_promt = ai_filters.get("filter_promt", "")
    score_threshold = ai_filters.get("score")
    if score_threshold is None:
        score_threshold = 5
    profile_text = settings_row.profile or ""

    # Also apply cost filter from ai_filters
    cost = ai_filters.get("cost")

    # Score all projects in parallel
    tasks = [
        score_project_relevance(
            project_title=p.get("title", ""),
            project_description=p.get("text", ""),
            profile_text=profile_text,
            filter_promt=filter_promt,
            api_key=api_key,
            provider=provider,
            avalible_providers=avalible_providers,
            model=model,
        )
        for p in projects
    ]
    scores = await asyncio.gather(*tasks, return_exceptions=True)

    filtered: list[dict[str, Any]] = []
    for proj, ai_score in zip(projects, scores):
        if isinstance(ai_score, Exception):
            logger.warning("AI scoring failed for project %d: %s", proj.get("id"), ai_score)
            ai_score = 0

        if ai_score < score_threshold:
            logger.debug(
                "Project %d filtered out: AI score %d < threshold %d. Title: %s",
                proj.get("id"), ai_score, score_threshold, proj.get("title"),
            )
            continue

        # Cost filter
        if cost:
            cost_obj = proj.get("cost", 0)
            # Handle both old format (int) and new format (dict)
            if isinstance(cost_obj, dict):
                price = cost_obj.get("min", 0)
            else:
                price = cost_obj if isinstance(cost_obj, (int, float)) else 0
            cost_from = cost.get("from")
            cost_to = cost.get("to")
            if cost_from is not None and price < cost_from:
                logger.debug("Project %d filtered out by cost (too low): %d < %d", proj.get("id"), price, cost_from)
                continue
            if cost_to is not None and price > cost_to:
                logger.debug("Project %d filtered out by cost (too high): %d > %d", proj.get("id"), price, cost_to)
                continue

        logger.info("Project %d passed AI filter: score=%d/10 (threshold=%d)", proj.get("id"), ai_score, score_threshold)
        filtered.append(proj)

    logger.info("AI filter: %d -> %d projects (threshold=%d)", len(projects), len(filtered), score_threshold)
    return filtered


async def _generate_responses(
    session: AsyncSession,
    projects: list[dict[str, Any]],
    settings_row: Settings,
) -> None:
    from app.services.ai_response_service import generate_ai_response

    ai_creds = settings_row.text_ai_credentials
    if not ai_creds:
        return

    api_key = ai_creds.get("api_key") or ""
    provider = ai_creds.get("provider") or ""
    avalible_providers = ai_creds.get("avalible_providers") or []
    model = ai_creds.get("model") or ""
    avalible_models = ai_creds.get("avalible_models") or []

    profile = settings_row.profile or ""
    system_prompt = settings_row.system_prompt or ""
    user_prompt_template = settings_row.user_prompt or ""

    if not api_key or not model:
        logger.warning("AI credentials incomplete, skipping response generation")
        return

    for proj in projects:
        try:
            response_text = await generate_ai_response(
                project_title=proj.get("title", ""),
                project_description=proj.get("text", ""),
                profile_text=profile,
                system_prompt=system_prompt,
                user_prompt_template=user_prompt_template,
                api_key=api_key,
                provider=provider,
                avalible_providers=avalible_providers,
                model=model,
                avalible_models=avalible_models,
            )
            proj["response"] = response_text if response_text else ""
        except Exception:
            logger.exception("Failed to generate response for project %s", proj.get("id"))
            proj["response"] = ""
