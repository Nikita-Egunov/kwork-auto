import asyncio
import logging
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings as app_settings
from app.models.announcement import Announcement
from app.models.settings import Settings
from app.services.browser_manager import browser_manager

logger = logging.getLogger(__name__)

KWORK_PROJECTS_URL = f"{app_settings.kwork_url}/projects"

_DEFAULT_MIN_MATCH_SCORE = 3


def _score_keyword_match(title: str, text: str, keywords: list[str]) -> int:
    combined = (title + " " + text).lower()
    score = 0
    for kw in keywords:
        if kw.lower() in combined:
            score += 1
    return score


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
    all_projects: list[dict[str, Any]] = []
    responses_count: int = 0

    # Always scrape pages 1, 2, 3
    SCRAPE_PAGES = 3

    try:
        for p in range(1, SCRAPE_PAGES + 1):
            url = f"{KWORK_PROJECTS_URL}?a=1&page={p}"
            logger.info("Scraping Kwork page %d: %s", p, url)
            await page.goto(url, wait_until="domcontentloaded")
            try:
                await page.wait_for_selector("a[href*='/projects/']", timeout=10_000)
            except Exception:
                logger.warning("No project links found on page %d", p)
                break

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
                logger.info("Clicked %d 'Показать полностью' elements on page %d", expand_count, p)
                if expand_count > 0:
                    await asyncio.sleep(0.5)
            except Exception:
                logger.warning("Failed to click expand elements on page %d", p, exc_info=True)

            # Extract responses count from page 1
            if p == 1:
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
                        // Walk up to find a container that has rouble signs
                        let node = el.parentElement;
                        for (let i = 0; i < 6; i++) {
                            if (!node) break;
                            if (node.innerText && node.innerText.includes('₽')) return node;
                            node = node.parentElement;
                        }
                        // Fallback: closest card-like element
                        return el.closest('[class*="card"], [class*="item"], li, article, div[id], div[class]') || el.parentElement.parentElement;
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

                    const cards = document.querySelectorAll('.wants-card');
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
                            const cost = Math.floor((costLower + (costHigher || costLower)) / 2);
                            results.push({id: parseInt(id), title: title, text: text, cost: cost, url: 'https://kwork.ru/projects/' + id});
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
                        const cost = Math.floor((costLower + (costHigher || costLower)) / 2);
                        return {id: id, title: title, text: text, cost: cost, url: 'https://kwork.ru/projects/' + id};
                    }).filter(p => p && p.id);
                }
            """)
            all_projects.extend(projects_data)
            logger.info("Scraped %d projects from page %d", len(projects_data), p)
            if p < SCRAPE_PAGES:
                await asyncio.sleep(2)
    finally:
        await page.close()

    if not all_projects:
        return [], 0, responses_count, disable_refresh

    # 3. Apply filters
    filtered = all_projects
    if not use_ai and filters:
        filtered = _apply_keyword_filters(filtered, filters)
    elif use_ai:
        filtered = await _apply_ai_filters(filtered, settings_row) if settings_row else all_projects

    logger.info("Filtered %d -> %d projects", len(all_projects), len(filtered))

    # 4. Generate AI responses for filtered projects
    if not disable_refresh and filtered:
        await _generate_responses(session, filtered, settings_row)  # type: ignore[arg-type]

    # 5. Save to DB (upsert) and paginate
    total = len(filtered)
    start = (page_num - 1) * per_page
    end = start + per_page
    page_items = filtered[start:end]

    for proj in filtered:
        existing = await session.get(Announcement, proj["id"])
        if existing:
            existing.title = proj["title"]
            existing.description = proj["text"]
            existing.price = proj["cost"]
            existing.url = proj["url"]
            if proj.get("response"):
                existing.response = proj["response"]
        else:
            announcement = Announcement(
                id=proj["id"],
                title=proj["title"],
                description=proj["text"],
                price=proj["cost"],
                url=proj["url"],
                response=proj.get("response"),
            )
            session.add(announcement)

    await session.commit()
    logger.info("Saved %d announcements to DB", len(filtered))

    return page_items, total, responses_count, disable_refresh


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
                return any(kw in text for kw in keywords)
            filtered = [p for p in filtered if matches_keywords(p)]

    if cost:
        cost_from = cost.get("from")
        cost_to = cost.get("to")
        def matches_cost(proj: dict[str, Any]) -> bool:
            price = proj.get("cost", 0)
            if cost_from is not None and price < cost_from:
                return False
            if cost_to is not None and price > cost_to:
                return False
            return True
        filtered = [p for p in filtered if matches_cost(p)]

    logger.info("Keyword+Cost filter: %d -> %d projects", len(projects), len(filtered))
    return filtered


async def _apply_ai_filters(
    projects: list[dict[str, Any]],
    settings_row: Settings,
) -> list[dict[str, Any]]:
    ai_filters = settings_row.ai_filters
    if not ai_filters:
        logger.warning("AI filtering enabled but ai_filters not configured")
        return projects

    filter_promt = ai_filters.get("filter_promt", "")
    cost = ai_filters.get("cost")
    filtered = projects

    if filter_promt:
        keywords = [w.strip().lower() for w in re.split(r"[,\s]+", filter_promt) if len(w.strip()) > 1]
        if keywords:
            scored: list[tuple[dict[str, Any], int]] = []
            for proj in filtered:
                score = _score_keyword_match(proj.get("title", ""), proj.get("text", ""), keywords)
                scored.append((proj, score))
            min_score = min(_DEFAULT_MIN_MATCH_SCORE, len(keywords))
            filtered = [p for p, s in scored if s >= min_score]
            logger.info("AI prompt match: %d -> %d projects (min_score=%d)", len(projects), len(filtered), min_score)

    if cost:
        cost_from = cost.get("from")
        cost_to = cost.get("to")
        def matches_cost(proj: dict[str, Any]) -> bool:
            price = proj.get("cost", 0)
            if cost_from is not None and price < cost_from:
                return False
            if cost_to is not None and price > cost_to:
                return False
            return True
        filtered = [p for p in filtered if matches_cost(p)]

    logger.info("AI filter: %d -> %d projects", len(projects), len(filtered))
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
