#!/usr/bin/env python3
"""Generate the animated SVG cards used by the Gen1Ai GitHub profile."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "profile"
CARDS = PROFILE / "cards"
ICONS_FILE = PROFILE / "icons.json"
USERNAME = "Gen1Ai"
DISPLAY_NAME = "M HUZYEFAH ALI"
ROLES = ["AI Engineer", "BSAI Student", "LLM Agent Builder", "Automation Engineer"]
COLLEGE = "SZABIST University"
LEARNING = "Agentic workflows / LLM systems (inferred)"
SKILLS = [
    "Agentic AI", "Artificial Intelligence", "Data Analysis",
    "AI-assisted Software Engineering", "Automation", "LLMs",
    "Prompt Engineering", "Chatbots", "Generative AI",
]
PROJECT_URLS = [
    "https://github.com/Gen1Ai/News-Reporter-Ai-Agent-",
    "https://github.com/Gen1Ai/gym-automation-project-",
    "https://github.com/Gen1Ai/inkwell-notebook",
    "https://github.com/Gen1Ai/Ai-agent-for-project-management",
]
LINKEDIN = "https://www.linkedin.com/in/m-huzyefah-ali/"
LINKEDIN_CERTIFICATIONS = "https://www.linkedin.com/in/m-huzyefah-ali/details/certifications/"
EMAIL = "h4huzy@gmail.com"
CERTIFICATIONS = [
    {"name": "Agentic AI Certified Foundation Associate", "issuer": "Oracle"},
    {"name": "Deloitte Australia - Data Analytics Job Simulation", "issuer": "Deloitte"},
    {"name": "Introduction to Transact-SQL", "issuer": "Microsoft"},
    {"name": "AI Foundations", "issuer": "OpenAI"},
    {"name": "Introduction to Generative AI and Agents", "issuer": "Microsoft"},
    {"name": "Claude Academy: AI Fluency - Framework and Foundations", "issuer": "Anthropic"},
]
PLATFORM_URLS = {
    "GitHub": f"https://github.com/{USERNAME}",
    "LinkedIn": LINKEDIN,
    "Email": "",
    "LeetCode": "https://leetcode.com/u/gen1ai/",
    "CodeChef": "https://www.codechef.com/users/gen1ai",
    "GeeksforGeeks": "https://www.geeksforgeeks.org/user/user_rtxyqji826z/",
    "HackerRank": "https://www.hackerrank.com/profile/gen1ai",
}
COMPETITIVE_HANDLES = {
    "LeetCode": "gen1ai",
    "CodeChef": "gen1ai",
    "GeeksforGeeks": "user_rtxyqji826z",
    "HackerRank": "gen1ai",
}

BG = "#0F1012"
BORDER = "#26292E"
INK = "#F3EEE6"
MUTED = "#A29C94"
TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"
HEAT = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]
COLORS = [TANGERINE, BLUSH, SAGE, BUTTER]
STATIC = os.environ.get("STATIC") == "1"
FONT_METRICS: dict[tuple[str, int], TTFont] = {}

FONT_URLS = {
    ("Bricolage", 500): "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-500-normal.woff",
    ("Bricolage", 700): "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-700-normal.woff",
    ("Bricolage", 800): "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-800-normal.woff",
    ("Fragment", 400): "https://cdn.jsdelivr.net/npm/@fontsource/fragment-mono@5.2.6/files/fragment-mono-latin-400-normal.woff",
}
SIMPLE_ICONS_URL = "https://cdn.jsdelivr.net/npm/simple-icons@14.15.0/_data/simple-icons.json"

TOOL_BRANDS = [
    ("Python", "python"), ("OpenAI", "openai"), ("n8n", "n8n"),
    ("LangChain", "langchain"), ("Hugging Face", "huggingface"),
    ("TensorFlow", "tensorflow"), ("PyTorch", "pytorch"), ("NumPy", "numpy"),
    ("Pandas", "pandas"), ("Jupyter", "jupyter"), ("Scikit-learn", "scikitlearn"),
    ("Docker", "docker"), ("Git", "git"), ("GitHub", "github"),
    ("GitHub Copilot", "githubcopilot"), ("Linux", "linux"),
    ("PostgreSQL", "postgresql"), ("MongoDB", "mongodb"),
    ("FastAPI", "fastapi"), ("Flask", "flask"), ("Streamlit", "streamlit"),
    ("Ollama", "ollama"), ("Google Cloud", "googlecloud"), ("AWS", "amazonaws"),
    ("Vercel", "vercel"), ("Next.js", "nextdotjs"), ("React", "react"),
    ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("HTML5", "html5"),
    ("CSS3", "css3"), ("Tailwind CSS", "tailwindcss"), ("Figma", "figma"),
    ("Postman", "postman"), ("Notion", "notion"), ("GitHub Actions", "githubactions"),
]
ICON_ASSETS = {
    "amazonaws": ("14.15.0", "amazonwebservices"),
    "linkedin": ("13.10.0", "linkedin"),
}
ICON_COLORS = {"linkedin": "0A66C2"}


def fetch(url: str, headers: dict[str, str] | None = None, timeout: int = 25) -> bytes:
    request = urllib.request.Request(url, headers=headers or {"User-Agent": "Gen1Ai-profile-cards"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def load_profile_data() -> dict:
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"User-Agent": "Gen1Ai-profile-cards", "Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    query = """
    query($login: String!) {
      user(login: $login) {
        login name avatarUrl createdAt
        followers { totalCount }
        repositories( first: 100, ownerAffiliations: OWNER, isFork: false,
                      orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount nodes { name description url stargazerCount isPrivate
            primaryLanguage { name color }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name color } }
            }
            repositoryTopics(first: 8) { nodes { topic { name } } }
          }
        }
        starredRepositories { totalCount }
        repositoriesContributedTo(first: 100, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) {
          totalCount
        }
        contributionsCollection {
          totalCommitContributions totalPullRequestContributions totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount date } }
          }
        }
        pullRequests { totalCount }
        issues { totalCount }
      }
    }
    """
    try:
        request = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode(),
            headers=headers,
            method="POST",
        )
        result = json.loads(urllib.request.urlopen(request, timeout=25).read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            f"GitHub GraphQL unavailable; refusing to render fake profile statistics ({exc})"
        ) from exc
    if result.get("errors"):
        raise RuntimeError(f"GitHub GraphQL returned errors: {result['errors']}")
    user = result.get("data", {}).get("user")
    if not user:
        raise ValueError(f"GitHub profile {USERNAME!r} was not found")

    nodes = user["repositories"]["nodes"]
    target_names = {urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1].lower() for url in PROJECT_URLS}
    projects = [repo for repo in nodes if repo["name"].lower() in target_names]
    projects.sort(key=lambda repo: next(
        (index for index, url in enumerate(PROJECT_URLS)
         if urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1].lower() == repo["name"].lower()),
        len(PROJECT_URLS),
    ))
    readme_summaries = fetch_project_readmes(headers)
    day_values = {}
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    for week in weeks:
        for day in week["contributionDays"]:
            day_values[day["date"]] = int(day["contributionCount"])
    now = dt.date.today()
    calendar_dates = sorted(day_values)[-371:]
    calendar = [day_values[day] for day in calendar_dates]
    recent = [day_values.get((now - dt.timedelta(days=offset)).isoformat(), 0) for offset in range(59, -1, -1)]
    languages = {}
    for repo in nodes:
        for edge in repo["languages"]["edges"]:
            lang = edge["node"]["name"]
            languages[lang] = languages.get(lang, 0) + int(edge["size"])
    total_bytes = sum(languages.values()) or 1
    language_list = sorted(
        [{"name": name, "bytes": size, "color": next(
            (edge["node"]["color"] for repo in nodes for edge in repo["languages"]["edges"]
             if edge["node"]["name"] == name), "#A29C94"),
          "percent": 100 * size / total_bytes} for name, size in languages.items()],
        key=lambda item: item["bytes"], reverse=True,
    )[:6]
    created_date = dt.date.fromisoformat(user["createdAt"][:10])
    age = max(0, now.year - created_date.year - ((now.month, now.day) < (created_date.month, created_date.day)))
    return {
        "login": user["login"], "name": user.get("name") or DISPLAY_NAME,
        "avatar": user.get("avatarUrl", ""), "created": user["createdAt"][:10],
        "age_years": age, "followers": user["followers"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(int(repo["stargazerCount"]) for repo in nodes),
        "contributed_to": user["repositoriesContributedTo"]["totalCount"],
        "contributions": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "year_prs": user["contributionsCollection"]["totalPullRequestContributions"],
        "year_issues": user["contributionsCollection"]["totalIssueContributions"],
        "calendar": calendar, "calendar_dates": calendar_dates, "recent": recent, "languages": language_list,
        "projects": projects, "readme_summaries": readme_summaries, "weeks": weeks[-52:],
    }

def unavailable_competitive_stats(platform: str, reason: Exception) -> dict:
    print(f"{platform} stats unavailable; showing a clear unavailable state ({reason})")
    return {
        "handle": COMPETITIVE_HANDLES[platform],
        "primary": "Stats unavailable",
        "secondary": "Could not load public profile",
    }


def fetch_leetcode_stats() -> dict:
    query = """
    query getCompetitiveStats($username: String!) {
      matchedUser(username: $username) {
        submitStats { acSubmissionNum { difficulty count } }
      }
      userContestRanking(username: $username) { rating }
    }
    """
    request = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=json.dumps({
            "query": query,
            "variables": {"username": COMPETITIVE_HANDLES["LeetCode"]},
        }).encode(),
        headers={
            "User-Agent": "Gen1Ai-profile-cards",
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com/",
        },
        method="POST",
    )
    result = json.loads(urllib.request.urlopen(request, timeout=25).read())
    matched_user = result.get("data", {}).get("matchedUser")
    if not matched_user:
        raise ValueError("LeetCode profile was not found")
    accepted = matched_user["submitStats"]["acSubmissionNum"]
    solved = next(item["count"] for item in accepted if item["difficulty"] == "All")
    contest = result.get("data", {}).get("userContestRanking")
    detail = f"Contest rating {round(contest['rating']):,}" if contest else "Not contest-rated"
    return {
        "handle": COMPETITIVE_HANDLES["LeetCode"],
        "primary": f"{solved:,} solved",
        "secondary": detail,
    }


def fetch_codechef_stats() -> dict:
    page = fetch(PLATFORM_URLS["CodeChef"]).decode("utf-8", errors="replace")
    solved_match = re.search(r"Total Problems Solved:\s*(\d[\d,]*)", page)
    rating_match = re.search(r'class="rating-number"[^>]*>\s*([\d,]+)', page)
    contest_match = re.search(r"Contests\s*\((\d+)\)", page)
    solved = int(solved_match.group(1).replace(",", "")) if solved_match else None
    rating = int(rating_match.group(1).replace(",", "")) if rating_match else None
    contests = int(contest_match.group(1)) if contest_match else None
    if solved is not None:
        primary = f"{solved:,} solved"
        detail = f"Rating {rating:,}" if rating is not None else "No contest rating"
    elif rating is not None:
        primary = f"{rating:,} rating"
        detail = f"{contests:,} rated contests" if contests is not None else "Contest rating"
    elif contests == 0:
        primary, detail = "Not rated", "0 rated contests"
    else:
        primary, detail = "Stats unavailable", "Could not read public profile"
    return {
        "handle": COMPETITIVE_HANDLES["CodeChef"],
        "primary": primary,
        "secondary": detail,
    }


def fetch_geeksforgeeks_stats() -> dict:
    page = fetch(PLATFORM_URLS["GeeksforGeeks"]).decode("utf-8", errors="replace")
    solved_match = re.search(r'(?<![A-Za-z0-9_])total_problems_solved\\?"\s*:\s*(\d+)', page)
    score_match = re.search(r'(?<![A-Za-z0-9_])score\\?"\s*:\s*(\d+)', page)
    if not solved_match or not score_match:
        raise ValueError("GeeksforGeeks profile stats were not present")
    return {
        "handle": COMPETITIVE_HANDLES["GeeksforGeeks"],
        "primary": f"{int(solved_match.group(1)):,} solved",
        "secondary": f"Score {int(score_match.group(1)):,}",
    }


def fetch_hackerrank_stats() -> dict:
    url = f"https://www.hackerrank.com/rest/hackers/{COMPETITIVE_HANDLES['HackerRank']}/scores_elo"
    result = json.loads(fetch(url).decode("utf-8"))
    if not isinstance(result, list):
        raise ValueError("HackerRank returned an unexpected stats response")
    practice_score = sum(
        float(track["practice"]["score"])
        for track in result
        if isinstance(track, dict) and isinstance(track.get("practice"), dict)
    )
    return {
        "handle": COMPETITIVE_HANDLES["HackerRank"],
        "primary": f"{practice_score:,.0f} practice points",
        "secondary": "Across public practice tracks",
    }


def load_competitive_stats() -> dict:
    loaders = {
        "LeetCode": fetch_leetcode_stats,
        "CodeChef": fetch_codechef_stats,
        "GeeksforGeeks": fetch_geeksforgeeks_stats,
        "HackerRank": fetch_hackerrank_stats,
    }
    platforms = {}
    for platform, loader in loaders.items():
        try:
            platforms[platform] = loader()
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError,
                KeyError, StopIteration, TypeError, ValueError) as exc:
            platforms[platform] = unavailable_competitive_stats(platform, exc)
    return {
        "platforms": platforms,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def extract_readme_summary(markdown: str) -> str:
    paragraph = []
    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if not line:
            if paragraph:
                break
            continue
        if (line.startswith("#") or line.startswith("![") or line.startswith("<")
                or line.startswith("```") or line.startswith("|")):
            continue
        line = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"<[^>]+>", "", line)
        line = re.sub(r"[`*_~]", "", line)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            paragraph.append(line)
    return " ".join(paragraph)


def fetch_project_readmes(headers: dict[str, str]) -> dict[str, str]:
    project_names = [
        urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1]
        for url in PROJECT_URLS
    ]
    variables = {"owner": USERNAME}
    selections = []
    declarations = []
    for index, name in enumerate(project_names):
        declarations.append(f"$name{index}: String!")
        variables[f"name{index}"] = name
        selections.append(
            f'r{index}: repository(owner: $owner, name: $name{index}) {{ '
            'object(expression: "HEAD:README.md") { ... on Blob { text } } }'
        )
    query = (
        "query($owner: String!, " + ", ".join(declarations) + ") { "
        + " ".join(selections) + " }"
    )
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers=headers,
        method="POST",
    )
    try:
        result = json.loads(urllib.request.urlopen(request, timeout=25).read())
    except urllib.error.URLError as exc:
        print(f"Project README query unavailable; using labelled descriptions ({exc})")
        return {}
    if result.get("errors"):
        print("Project README query returned GraphQL errors; using available README summaries only")
    summaries = {}
    for index, name in enumerate(project_names):
        repo = result.get("data", {}).get(f"r{index}") or {}
        readme = repo.get("object") or {}
        summary = extract_readme_summary(readme.get("text") or "")
        if summary:
            summaries[name.lower()] = summary
    return summaries


def get_avatar(data: dict) -> tuple[str, Image.Image]:
    url = data.get("avatar") or f"https://github.com/{USERNAME}.png?size=320"
    try:
        raw = fetch(url)
        from io import BytesIO
        image = Image.open(BytesIO(raw)).convert("RGB")
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("ascii"), image
    except Exception as exc:
        print(f"Avatar unavailable; using a generated placeholder ({exc})")
        image = Image.new("RGB", (256, 256), "#4C7A38")
        draw = ImageDraw.Draw(image)
        draw.ellipse((54, 35, 202, 183), fill="#FFD45C")
        draw.arc((40, 100, 216, 270), 180, 360, fill="#F3EEE6", width=16)
        from io import BytesIO
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("ascii"), image


def load_icons() -> dict:
    requested = {slug for _, slug in TOOL_BRANDS}
    requested |= {"github", "linkedin", "leetcode", "codechef", "geeksforgeeks", "hackerrank", "gmail"}
    if ICONS_FILE.exists():
        try:
            existing = json.loads(ICONS_FILE.read_text())
            if requested.issubset(existing.keys()) and all(
                existing[slug].get("path") != "M12 2 22 20H2Z" for slug in requested
            ):
                return existing
        except (OSError, json.JSONDecodeError):
            pass
    raw = json.loads(fetch(SIMPLE_ICONS_URL))
    titles = {
        re.sub(r"[^a-z0-9]", "", item["title"].lower()): item
        for item in raw if isinstance(item, dict) and item.get("title")
    }
    title_aliases = {"nextdotjs": "nextjs", "amazonaws": "amazonwebservices"}
    icons = {}
    for slug in requested:
        metadata = titles.get(title_aliases.get(slug, slug))
        if not metadata and slug != "linkedin":
            continue
        version, asset_slug = ICON_ASSETS.get(slug, ("14.15.0", slug))
        svg_url = f"https://cdn.jsdelivr.net/npm/simple-icons@{version}/icons/{asset_slug}.svg"
        try:
            svg = ET.fromstring(fetch(svg_url))
        except urllib.error.HTTPError as exc:
            print(f"Simple Icons asset unavailable for {slug}: {exc}")
            continue
        paths = [node.get("d", "") for node in svg.iter()
                 if node.tag.endswith("path") and node.get("d")]
        if paths:
            icons[slug] = {
                "title": metadata["title"] if metadata else "LinkedIn",
                "hex": metadata["hex"] if metadata else ICON_COLORS[slug],
                "path": " ".join(paths),
            }
    missing = requested - icons.keys()
    if missing:
        raise RuntimeError(f"Simple Icons path data unavailable for: {', '.join(sorted(missing))}")
    ICONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    ICONS_FILE.write_text(json.dumps(icons, indent=2, sort_keys=True) + "\n")
    return icons


def download_font(url: str) -> bytes:
    cache = PROFILE / ".font-cache"
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / url.rsplit("/", 1)[-1]
    if not target.exists():
        target.write_bytes(fetch(url))
    return target.read_bytes()


def font_width(font: TTFont, value: str, size: float) -> float:
    cmap = font.getBestCmap()
    metrics = font["hmtx"].metrics
    units = font["head"].unitsPerEm
    return sum(metrics.get(cmap.get(ord(char), ".notdef"), (0, 0))[0] for char in value) * size / units


def measured_width(value: str, size: float, weight: int = 500,
                   family: str = "Bricolage") -> float:
    font = FONT_METRICS.get((family, weight))
    return font_width(font, value, size) if font else len(value) * size * .55


def fit_text(value: str, max_width: float, size: float, weight: int = 500,
             family: str = "Bricolage") -> str:
    if measured_width(value, size, weight, family) <= max_width:
        return value
    shortened = value
    while shortened and measured_width(shortened + "...", size, weight, family) > max_width:
        shortened = shortened[:-1]
    return shortened.rstrip() + "..."


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def text(x: float, y: float, value: object, size: float = 18, color: str = INK,
         weight: int = 500, family: str = "Bricolage", attrs: str = "") -> str:
    value = str(value)
    width = measured_width(value, size, weight, family)
    return (f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-family="{family}" '
            f'font-size="{size}" font-weight="{weight}" textLength="{width:.2f}" '
            f'lengthAdjust="spacingAndGlyphs" {attrs}>{esc(value)}</text>')


def rect(x: float, y: float, w: float, h: float, fill: str, radius: float = 12,
         stroke: str = "none", sw: float = 1, attrs: str = "") -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {attrs}/>')


def icon(slug: str, x: float, y: float, size: float, icons: dict,
         color: str | None = None, opacity: float = 1) -> str:
    spec = icons.get(slug, {"path": "M12 2 22 20H2Z", "hex": "F3EEE6"})
    tint = color or f"#{spec['hex']}"
    return (f'<svg x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" '
            f'viewBox="0 0 24 24" fill="{tint}" opacity="{opacity}">'
            f'<path d="{spec["path"]}"/></svg>')


def darken_brand(hex_color: str) -> str:
    value = hex_color.lstrip("#")
    if len(value) != 6:
        return "#34312D"
    red, green, blue = (int(value[offset:offset+2], 16) for offset in (0, 2, 4))
    luminance = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255
    factor = .44 if luminance > .78 else (.66 if luminance > .58 else 1)
    return f"#{int(red*factor):02X}{int(green*factor):02X}{int(blue*factor):02X}"


def card_shell(width: int, height: int, inner: str, defs: str = "") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
      width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
      <title>GitHub profile card</title><defs>{defs}
      <linearGradient id="cardbg" x2="1" y2="1"><stop stop-color="#151619"/><stop offset="1" stop-color="{BG}"/></linearGradient>
      <linearGradient id="ring" x2="1" y2="1"><stop stop-color="{TANGERINE}"/><stop offset=".48" stop-color="{BUTTER}"/><stop offset="1" stop-color="{SAGE}"/></linearGradient>
      <linearGradient id="gold" x2="0" y2="1"><stop stop-color="#FFF1A8"/><stop offset=".48" stop-color="#DDAE32"/><stop offset="1" stop-color="#805318"/></linearGradient>
      <linearGradient id="silver" x2="0" y2="1"><stop stop-color="#FFF"/><stop offset=".48" stop-color="#A8ADB4"/><stop offset="1" stop-color="#585E65"/></linearGradient>
      <linearGradient id="bronze" x2="0" y2="1"><stop stop-color="#FFCF9A"/><stop offset=".48" stop-color="#BD7043"/><stop offset="1" stop-color="#603827"/></linearGradient>
      <linearGradient id="activityFace" x2="0" y2="1"><stop stop-color="#FFD45C"/><stop offset="1" stop-color="#FF8A3D"/></linearGradient>
      <radialGradient id="ball" cx=".28" cy=".2"><stop stop-color="#FFFDF8"/><stop offset=".5" stop-color="#E9E1D4"/><stop offset=".82" stop-color="#B7AD9E"/><stop offset="1" stop-color="#514B43"/></radialGradient>
      <filter id="shadow" x="-.5" y="-.5" width="2" height="2"><feGaussianBlur stdDeviation="3"/></filter>
      </defs><style>
      @font-face{{font-family:Bricolage;font-weight:500;src:url(__BRICOLAGE_500__)}}
      @font-face{{font-family:Bricolage;font-weight:700;src:url(__BRICOLAGE_700__)}}
      @font-face{{font-family:Bricolage;font-weight:800;src:url(__BRICOLAGE_800__)}}
      @font-face{{font-family:Fragment;font-weight:400;src:url(__FRAGMENT_400__)}}
      *{{box-sizing:border-box}}
      .surface{{fill:url(#cardbg);stroke:{BORDER};stroke-width:1.5}}
      .mono{{font-family:Fragment,monospace}}
      .fade{{fill:{MUTED}}}
      @keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
      @keyframes glow{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
      @keyframes spin{{to{{transform:rotate(360deg)}}}}
      @keyframes cursor{{50%{{opacity:0}}}}
      @keyframes shimmer{{0%{{transform:translateX(-150%)}}100%{{transform:translateX(450%)}}}}
      @media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}} animate,animateTransform,animateMotion{{display:none}}}}
      </style>
      {rect(2, 2, width - 4, height - 4, "url(#cardbg)", 18, BORDER, 1.5, 'class="surface"')}
      {inner}</svg>'''


def tile_avatar(data_uri: str, image: Image.Image, static: bool) -> str:
    size, cx, cy = 232, 153, 212
    grid = 24
    cell = size / grid
    sampled = image.resize((grid, grid), Image.Resampling.BILINEAR)
    parts = ['<defs><clipPath id="avatarClip"><circle cx="153" cy="212" r="112"/></clipPath>'
             '<linearGradient id="scan" x2="0" y2="1"><stop stop-color="#FFF" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#FFF" stop-opacity=".45"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>'
             '<linearGradient id="avatarFade"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff"/></linearGradient></defs>']
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="122" fill="none" stroke="url(#ring)" stroke-width="8" class="avatar-ring"/>')
    parts.append('<g transform="translate(153 212)" class="ring-spin"><circle r="126" fill="none" stroke="#FF8A3D" stroke-opacity=".22" stroke-width="1"/></g>')
    parts.append('<circle cx="153" cy="212" r="112" fill="#26292E"/>')
    parts.append(f'<image class="avatar-photo" x="41" y="100" width="224" height="224" clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice" href="data:image/png;base64,{data_uri}"/>')
    parts.append('<g class="avatar-tiles" clip-path="url(#avatarClip)">')
    for row in range(grid):
        for col in range(grid):
            px, py = col * cell, row * cell
            if (px + cell / 2 - size / 2) ** 2 + (py + cell / 2 - size / 2) ** 2 > (size / 2) ** 2:
                continue
            color = sampled.getpixel((col, row))
            tint = f"rgb({color[0]},{color[1]},{color[2]})"
            dx = ((col * 37 + row * 17) % 110) - 55
            dy = ((row * 29 + col * 11) % 130) - 65
            rotation = ((col * 13 + row * 7) % 100) - 50
            delay = ((col * 19 + row * 7) % 70) / 100
            parts.append(
                f'<rect class="tile" x="{41 + px:.2f}" y="{100 + py:.2f}" width="{cell + .35:.2f}" '
                f'height="{cell + .35:.2f}" fill="{tint}" style="--dx:{dx}px;--dy:{dy}px;--rot:{rotation}deg;--delay:{delay}s"/>'
            )
    parts.append('</g>')
    if not static:
        parts.append('''<style>
        .avatar-photo{opacity:.08;animation:photo-cycle 14s ease-in-out infinite}
        .tile{transform-origin:center;animation:tile-cycle 14s cubic-bezier(.2,.8,.2,1) var(--delay) infinite}
        .avatar-ring{transform-origin:153px 212px;animation:spin 12s linear infinite}
        .scan-bar{animation:scan-cycle 14s ease-in-out infinite}
        @media(prefers-reduced-motion:reduce){.tile{display:none!important}.avatar-photo{opacity:1!important}}
        @keyframes tile-cycle{0%,6%{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(var(--rot)) scale(.2)}
        18%,47%{opacity:1;transform:translate(0,0) rotate(0) scale(1)}
        62%{opacity:0;transform:translate(calc(var(--dx)*-.8),calc(var(--dy)*-1.1)) rotate(calc(var(--rot)*-1)) scale(.25)}
        100%{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(var(--rot)) scale(.2)}}
        @keyframes photo-cycle{0%,28%{opacity:.08}38%,54%{opacity:1}72%,100%{opacity:.08}}
        @keyframes scan-cycle{0%,36%{transform:translateY(-260px);opacity:0}42%{opacity:.8}
        48%{transform:translateY(260px);opacity:0}100%{transform:translateY(260px);opacity:0}}
        </style>''')
        parts.append('<rect class="scan-bar" x="38" y="100" width="230" height="3" fill="url(#scan)" clip-path="url(#avatarClip)"/>')
    else:
        parts.append('<style>.tile{display:none}.avatar-photo{opacity:1}</style>')
    return "".join(parts)


def ring_heat(data: dict) -> str:
    values = data["calendar"][-364:]
    chunks = []
    cx, cy = 153, 212
    for index in range(52):
        angle = math.radians(index * 360 / 52 - 90)
        value = sum(values[index * 7:index * 7 + 7])
        level = min(5, int(value / 12))
        x1, y1 = cx + math.cos(angle) * 132, cy + math.sin(angle) * 132
        x2, y2 = cx + math.cos(angle) * (149 + min(7, value / 7)), cy + math.sin(angle) * (149 + min(7, value / 7))
        chunks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{HEAT[level]}" stroke-width="3.5" stroke-linecap="round"/>')
    return "".join(chunks)


def get_views_badge() -> str:
    url = f"https://komarev.com/ghpvc/?username={USERNAME}&label=&color=FF8A3D&style=flat-square"
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Gen1Ai-profile-cards"})
        with urllib.request.urlopen(request, timeout=20) as response:
            mime = response.headers.get_content_type()
            return f"data:{mime};base64," + base64.b64encode(response.read()).decode("ascii")
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"Profile-views badge unavailable; using a labelled badge ({exc})")
        return ""


def render_header(data: dict, icons: dict, avatar: tuple[str, Image.Image],
                  views_badge: str, static: bool) -> str:
    data_uri, image = avatar
    content = [tile_avatar(data_uri, image, static), ring_heat(data)]
    content += [text(355, 93, "~/github $ whoami", 16, SAGE, 400, "Fragment"),
                text(355, 170, DISPLAY_NAME, 70, INK, 800)]
    if static:
        static_role = f"{ROLES[0]}  /  {ROLES[1]}"
        content.append(text(355, 210, static_role, 19, TANGERINE, 700, "Fragment"))
        role_width = measured_width(static_role, 19, 400, "Fragment")
        content.append(rect(355+role_width+5, 192, 8, 22, TANGERINE, 2))
    content.append('<path d="m354 240 8-5 8 5-8 5Zm3 3v6h10v-6m-7 0v6" fill="none" stroke="#A29C94" stroke-width="1.5" stroke-linejoin="round"/>')
    content.append('<path d="M355 271h14v11h-14Zm3 3h8m-8 3h6" fill="none" stroke="#A29C94" stroke-width="1.5"/>')
    content.append(text(382, 248, f"COLLEGE  /  {COLLEGE}", 17, MUTED))
    content.append(text(382, 280, f"LEARNING  /  {LEARNING}", 17, MUTED))
    metrics = [("FOLLOWERS", data["followers"], SAGE), ("STARS", data["stars"], BUTTER),
               ("REPOSITORIES", data["repos"], BLUSH), ("YEARLY CONTRIBUTIONS", data["contributions"], TANGERINE)]
    for index, (label, value, color) in enumerate(metrics):
        x = 355 + index * 205
        content.append(text(x, 371, f"{value:,}", 28, color, 800))
        content.append(text(x, 396, label, 11, MUTED, 400, "Fragment"))
    content.append(text(355, 440, "PROFILE VIEWS", 12, MUTED, 400, "Fragment"))
    if views_badge:
        content.append(f'<a href="https://github.com/{USERNAME}"><image x="480" y="419" width="142" height="28" href="{views_badge}"/></a>')
    else:
        content.append(rect(480, 419, 142, 25, "#35251B", 5, TANGERINE))
        content.append(text(491, 436, "VIEWS UNAVAILABLE", 9, TANGERINE, 400, "Fragment"))
    # Orbiting brand marks; all are vector paths held in icons.json.
    orbit = TOOL_BRANDS[:8]
    for i, (name, slug) in enumerate(orbit):
        angle = math.radians(i * 45 - 90)
        x, y = 154 + math.cos(angle) * 178 - 13, 212 + math.sin(angle) * 178 - 13
        content.append(f'<circle cx="{x+13:.1f}" cy="{y+13:.1f}" r="18" fill="{BG}" stroke="{BORDER}"/>')
        content.append(icon(slug, x, y, 26, icons))
    content.append('<circle cx="247" cy="296" r="8" fill="#0F1012" stroke="#0F1012" stroke-width="3"/><circle cx="247" cy="296" r="6" fill="#8FD694"/>')
    content.append(text(264, 301, "AVAILABLE", 10, SAGE, 400, "Fragment"))
    if not static:
        roles = ROLES[:4]
        content.append('<defs>')
        for i, role in enumerate(roles):
            role_width = measured_width(role, 19, 400, "Fragment")
            content.append(f'<clipPath id="role-clip-{i}"><rect class="role-mask-{i}" x="355" y="181" width="0" height="40"/></clipPath>')
        content.append('</defs>')
        for i, role in enumerate(roles):
            role_width = measured_width(role, 19, 400, "Fragment")
            role_text = text(355, 210, role, 19, TANGERINE, 400, "Fragment",
                             f'clip-path="url(#role-clip-{i})"')
            content.append(f'<g class="role role-{i}">{role_text}')
            content.append(f'<rect x="355" y="191" width="8" height="22" rx="2" fill="#FF8A3D" class="typing-cursor role-cursor-{i}"/></g>')
        style = ['.role{opacity:0}.typing-cursor{animation:cursor .8s step-end infinite}']
        for i, role in enumerate(roles):
            start = i * 25
            type_end = start + 7
            hold_end = start + 23
            end = min(100, start + 25)
            role_width = measured_width(role, 19, 400, "Fragment")
            style.append(f'.role-{i}{{animation:role-visible-{i} 16s steps(1,end) infinite}}')
            style.append(f'.role-mask-{i}{{animation:role-type-{i} 16s steps({max(8,len(role))},end) infinite}}')
            style.append(f'@keyframes role-visible-{i}{{{start}%,{hold_end}%{{opacity:1}}{end}%,100%{{opacity:0}}}}')
            style.append(f'@keyframes role-type-{i}{{{start}%,{start+1}%{{width:0}}{type_end}%{{width:{role_width:.2f}px}}{hold_end}%{{width:{role_width:.2f}px}}{end}%,100%{{width:0}}}}')
            style.append(f'.role-cursor-{i}{{animation:cursor .8s step-end infinite,role-cursor-move-{i} 16s steps({max(8,len(role))},end) infinite}}')
            style.append(f'@keyframes role-cursor-move-{i}{{{start}%,{start+1}%{{transform:translateX(0)}}{type_end}%,{hold_end}%{{transform:translateX({role_width:.2f}px)}}{end}%,100%{{transform:translateX(0)}}}}')
        cursor_position = measured_width(roles[0], 19, 400, "Fragment")
        style.append(f'@media(prefers-reduced-motion:reduce){{.role-0{{opacity:1!important}}.role-mask-0{{width:1000px!important}}.typing-cursor{{animation:none}}.role-cursor-0{{transform:translateX({cursor_position:.2f}px)}}}}')
        content.append(f'<style>{"".join(style)}</style>')
    return card_shell(1280, 490, "".join(content))


def render_about(data: dict, avatar_uri: str, static: bool) -> str:
    chat = []
    chat.append('<defs><clipPath id="miniAvatar"><circle cx="57" cy="54" r="20"/></clipPath></defs>')
    chat.append(f'<image x="37" y="34" width="40" height="40" clip-path="url(#miniAvatar)" href="data:image/png;base64,{avatar_uri}"/>')
    chat.append('<circle cx="73" cy="68" r="5" fill="#8FD694"/>')
    chat.append(text(90, 50, "M HUZYEFAH ALI", 16, INK, 700))
    chat.append(text(90, 72, "online / usually replies in a commit", 12, SAGE, 400, "Fragment"))
    chat.append('<path d="M32 93H1248" stroke="#26292E"/>')
    pairs = [
        ("What are you building?", "AI agents that turn busywork into useful workflows."),
        ("What do you work with?", "Python, LLMs, n8n and thoughtful automation."),
        ("What are you studying?", "Artificial Intelligence at SZABIST University."),
        ("What do you enjoy?", "Making software feel a little more human."),
    ]
    for i, (question, answer) in enumerate(pairs):
        y = 123 + i * 75
        if not static:
            dots = f'<g class="typing typing-{i}"><circle cx="70" cy="{y+12}" r="4" fill="#A29C94"/><circle cx="83" cy="{y+12}" r="4" fill="#A29C94"/><circle cx="96" cy="{y+12}" r="4" fill="#A29C94"/></g>'
            chat.append(dots)
            chat.append(f'<style>.typing-{i}{{animation:typing 22s ease-in-out {i*5.5}s infinite}}.typing-{i} circle{{animation:dot-bounce .65s ease-in-out infinite alternate}}.typing-{i} circle:nth-child(2){{animation-delay:.12s}}.typing-{i} circle:nth-child(3){{animation-delay:.24s}}.bubble-{i}{{animation:bubble 22s ease-in-out {i*5.5}s infinite;transform-origin:center}}@keyframes typing{{0%,8%{{opacity:1}}10%,100%{{opacity:0}}}}@keyframes dot-bounce{{to{{transform:translateY(-5px)}}}}@keyframes bubble{{0%,9%{{opacity:0;transform:scale(.8) translateY(8px)}}11%,100%{{opacity:1;transform:scale(1) translateY(0)}}}}@media(prefers-reduced-motion:reduce){{.typing{{display:none!important}}.bubble-{i}{{opacity:1!important;transform:none!important}}}}</style>')
        qwidth = min(460, 28 + measured_width(question, 15))
        awidth = min(700, 36 + measured_width(answer, 14))
        chat.append(f'<g class="bubble-{i}">{rect(48, y, qwidth, 37, "#26292E", 15)}{text(63, y+24, question, 15, INK)}</g>')
        chat.append(f'<g class="bubble-{i}">{rect(1232-awidth, y+39, awidth, 35, TANGERINE, 15)}{text(1248-awidth, y+62, answer, 14, BG, 700)}</g>')
    return card_shell(1280, 440, "".join(chat))


def render_stack(icons: dict, static: bool) -> str:
    parts = [text(48, 57, "03  /  THE TOOLKIT", 13, TANGERINE, 400, "Fragment"),
             text(48, 97, "A little bit of everything, on purpose.", 31, INK, 800)]
    ring_specs = [
        ("BUILD", 235, 278, 185, 64, TANGERINE, TOOL_BRANDS[:12]),
        ("THINK", 640, 278, 185, 64, SAGE, TOOL_BRANDS[12:24]),
        ("SHIP", 1045, 278, 185, 64, BUTTER, TOOL_BRANDS[24:]),
    ]
    for ring_index, (label, cx, cy, rx, ry, color, brands) in enumerate(ring_specs):
        back_items, front_items = [], []
        back_items.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{color}" stroke-opacity=".23" stroke-width="1.5"/>')
        parts.append(text(cx-rx, 148, label, 12, color, 400, "Fragment"))
        for i, (name, slug) in enumerate(brands):
            angle = 2 * math.pi * i / len(brands) - math.pi / 2
            x, y = cx + math.cos(angle) * rx, cy + math.sin(angle) * ry
            back = math.sin(angle) < 0
            scale = .74 if back else 1.0
            ball = 19 * scale
            group = f'<g class="tool tool-{ring_index}-{i}">'
            group += f'<ellipse cx="{x:.1f}" cy="{y+ball+4:.1f}" rx="{ball*.8:.1f}" ry="4" fill="#000" opacity=".35" filter="url(#shadow)"/>'
            group += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{ball:.1f}" fill="url(#ball)" stroke="#FFF" stroke-opacity=".22"/>'
            group += f'<circle cx="{x-ball*.25:.1f}" cy="{y-ball*.4:.1f}" r="{ball*.24:.1f}" fill="#FFF" opacity=".7"/>'
            brand = icons.get(slug, {})
            logo_color = darken_brand(brand.get("hex", "222222"))
            group += icon(slug, x-ball*.49, y-ball*.49, ball*.98, icons, logo_color)
            group += '</g>'
            if not static:
                duration = 22 + ring_index * 4
                group = (group[:-4] +
                         f'<animateTransform attributeName="transform" type="translate" values="0 9;0 0;0 9" dur="{duration}s" repeatCount="indefinite"/>'
                         f'<animateTransform attributeName="transform" type="scale" values="{scale};{1.05 if not back else .8};{scale}" dur="{duration}s" repeatCount="indefinite" additive="sum"/>'
                         f'<animate attributeName="opacity" values="{.45 if back else .8};1;{.45 if back else .8}" dur="{duration}s" repeatCount="indefinite"/>'
                         '</g>')
            (back_items if back else front_items).append(group)
        if not static:
            rotation = 360 if ring_index % 2 == 0 else -360
            layer = (f'<g class="ring-orbit-{ring_index}">' + "".join(back_items + front_items) +
                     f'<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};{rotation} {cx} {cy}" dur="{32+ring_index*8}s" repeatCount="indefinite"/></g>')
        else:
            layer = "".join(back_items + front_items)
        parts.append(layer)
    if not static:
        parts.append('<style>.tool{transform-box:fill-box;transform-origin:center;animation:bob 4.5s ease-in-out infinite}</style>')
    for row, skills in enumerate((SKILLS[:5], SKILLS[5:])):
        widths = [measured_width(skill, 11) + 24 for skill in skills]
        gap = 10
        x = (1280 - sum(widths) - gap * (len(skills) - 1)) / 2
        y = 378 + row * 37
        for index, (skill, width) in enumerate(zip(skills, widths)):
            color = COLORS[(index + row) % len(COLORS)]
            parts.append(rect(x, y, width, 25, "#1B1D20", 12, BORDER))
            parts.append(text(x + 12, y + 17, skill, 11, color))
            x += width + gap
    return card_shell(1280, 480, "".join(parts))


def render_stats(data: dict, static: bool) -> str:
    values = [("Commits", data["commits"], TANGERINE), ("Pull requests", data["prs"], BUTTER),
              ("Issues", data["issues"], SAGE), ("Stars", data["stars"], BLUSH)]
    parts = [text(30, 48, "04A  /  GITHUB STATS", 12, TANGERINE, 400, "Fragment"),
             text(30, 88, "Built in public", 30, INK, 800)]
    parts.append('<path d="M55 331 355 281 565 316 264 369Z" fill="#1B1D21" stroke="#363A40"/>')
    max_value = max(1, max(value for _, value, _ in values))
    for index, (label, value, color) in enumerate(values):
        x = 90 + index * 112
        h = 70 + 115 * math.log1p(value) / math.log1p(max_value)
        parts.append(f'<g class="stat-bar-{index}" style="--delay:{index*.16:.2f}s">')
        parts.append(f'<path d="M{x} {330-h}l28 -13 45 12 -28 13Z" fill="{color}" opacity=".72"/>')
        parts.append(f'<path d="M{x} {330-h}v{h}l45 12v-{h}Z" fill="{color}" opacity=".55"/>')
        parts.append(f'<path d="M{x+28} {317-h}l45 12v{h}l-45 -12Z" fill="{color}"/></g>')
        parts.append(text(x+15, 310-h, f"{value:,}", 16, INK, 700, attrs=f'class="bar-value-{index}" style="--delay:{index*.16:.2f}s"'))
        parts.append(text(x-2, 397, label.upper(), 10, MUTED, 400, "Fragment"))
        if not static:
            parts.append(f'<style>.stat-bar-{index}{{transform-box:fill-box;transform-origin:center bottom;animation:bar-rise 1s cubic-bezier(.2,.8,.2,1) var(--delay) both}}.bar-value-{index}{{opacity:0;animation:value-pop .35s ease-out calc(var(--delay) + .55s) forwards}}@keyframes bar-rise{{from{{transform:scaleY(.03);opacity:.2}}to{{transform:scaleY(1);opacity:1}}}}@keyframes value-pop{{to{{opacity:1;transform:translateY(-5px)}}}}@media(prefers-reduced-motion:reduce){{.stat-bar-{index}{{animation:none!important;transform:none!important}}.bar-value-{index}{{opacity:1!important;transform:none!important}}}}</style>')
    yearly_contributions = data["contributions"]
    rank = next((name for threshold, name in [
        (1000, "S"), (750, "A+"), (500, "A"), (250, "A-"), (100, "B+"), (0, "B"),
    ] if yearly_contributions >= threshold), "B")
    coin_face = (
        f'<circle cx="482" cy="137" r="61" fill="url(#gold)" stroke="#FFE28A" stroke-width="3"/>'
        f'<circle cx="482" cy="137" r="49" fill="none" stroke="#83541C" stroke-width="2"/>'
    )
    parts.append(f'<g class="coin">{coin_face}</g>')
    parts.append(text(482, 153, rank, 38, "#573713", 800, attrs='class="rank-engraving" text-anchor="middle"'))
    parts.append(text(482, 65, "YEARLY CONTRIBUTION RANK", 10, BUTTER, 400,
                      "Fragment", 'text-anchor="middle"'))
    if not static:
        parts.append('<style>.coin{transform-origin:482px 137px;transform-style:preserve-3d;animation:coin-flip 6s ease-in-out infinite}.rank-engraving{transform-origin:482px 137px;animation:rank-flip 6s ease-in-out infinite}@keyframes coin-flip{0%,45%{transform:perspective(500px) rotateY(0)}55%,95%{transform:perspective(500px) rotateY(180deg)}100%{transform:perspective(500px) rotateY(360deg)}}@keyframes rank-flip{0%,45%,55%,100%{transform:scaleX(1)}50%{transform:scaleX(0)}}</style>')
    return card_shell(630, 440, "".join(parts))


def render_languages(data: dict, static: bool) -> str:
    parts = [text(28, 48, "04B  /  MOST USED LANGUAGES", 12, SAGE, 400, "Fragment"),
             text(28, 88, "Where the bytes go", 30, INK, 800)]
    languages = data["languages"][:5]
    if not languages:
        parts.append(text(315, 253, "No language data available", 15, MUTED, 500,
                          attrs='text-anchor="middle"'))
        return card_shell(630, 440, "".join(parts))
    cx, cy, outer, inner = 205, 253, 120, 73
    angle = -math.pi / 2
    total = sum(item["percent"] for item in languages) or 100
    for index, item in enumerate(languages):
        sweep = 2 * math.pi * item["percent"] / total
        end = angle + sweep
        large = 1 if sweep > math.pi else 0
        x1, y1 = cx + outer * math.cos(angle), cy + outer * math.sin(angle)
        x2, y2 = cx + outer * math.cos(end), cy + outer * math.sin(end)
        ix2, iy2 = cx + inner * math.cos(end), cy + inner * math.sin(end)
        ix1, iy1 = cx + inner * math.cos(angle), cy + inner * math.sin(angle)
        color = [TANGERINE, BUTTER, SAGE, BLUSH, "#D7C2A0"][index % 5]
        path = f"M{x1:.2f},{y1:.2f} A{outer},{outer} 0 {large} 1 {x2:.2f},{y2:.2f} L{ix2:.2f},{iy2:.2f} A{inner},{inner} 0 {large} 0 {ix1:.2f},{iy1:.2f}Z"
        parts.append(f'<g class="language-slice-{index}">')
        parts.append(f'<path d="M{x1:.2f},{y1+14:.2f} A{outer},{outer} 0 {large} 1 {x2:.2f},{y2+14:.2f} L{ix2:.2f},{iy2+14:.2f} A{inner},{inner} 0 {large} 0 {ix1:.2f},{iy1+14:.2f}Z" fill="#000" opacity=".2"/>')
        parts.append(f'<path d="{path}" fill="{color}" stroke="{BG}" stroke-width="3"/>')
        if not static:
            parts.append(f'<animateTransform attributeName="transform" type="translate" values="0 -22;0 0" dur=".7s" begin="{index*.11}s" fill="freeze"/>')
            if index == 0:
                parts.append('<animateTransform attributeName="transform" type="translate" values="0 0;0 -8;0 0" dur="6s" begin="1s" repeatCount="indefinite" additive="sum"/>')
        parts.append("</g>")
        angle = end
        y = 174 + index * 45
        parts.append(rect(378, y-15, 12, 12, color, 3))
        parts.append(text(401, y-4, item["name"][:17], 15, INK, 500))
        parts.append(text(582, y-4, f'{item["percent"]:.1f}%', 14, MUTED, 400, "Fragment", 'text-anchor="end"'))
    parts.append(text(205, 258, "LANG", 13, MUTED, 400, "Fragment", 'text-anchor="middle"'))
    parts.append(text(205, 280, "BYTES", 10, MUTED, 400, "Fragment", 'text-anchor="middle"'))
    return card_shell(630, 440, "".join(parts))


def render_streak(data: dict, static: bool) -> str:
    contributions = data["calendar"]
    total = sum(contributions)
    today_key = dt.date.today().isoformat()
    day_index = data["calendar_dates"].index(today_key) if today_key in data["calendar_dates"] else len(contributions)-1
    today_values = contributions[:day_index+1]
    streak = 0
    for value in reversed(today_values):
        if value == 0:
            break
        streak += 1
    if streak == 0 and today_values and today_values[-1] == 0:
        for value in reversed(today_values[:-1]):
            if value == 0:
                break
            streak += 1
    current_start = day_index - streak + 1 if streak else None
    current_range = (f'{dt.date.fromisoformat(data["calendar_dates"][current_start]).strftime("%b %d")} - '
                     f'{dt.date.fromisoformat(today_key).strftime("%b %d, %Y")}' if current_start is not None
                     else "No active streak")
    longest, run, run_start, longest_range = 0, 0, 0, "No streak recorded"
    for index, value in enumerate(today_values):
        if value:
            if run == 0:
                run_start = index
            run += 1
            if run > longest:
                longest = run
                longest_range = (f'{dt.date.fromisoformat(data["calendar_dates"][run_start]).strftime("%b %d")} - '
                                 f'{dt.date.fromisoformat(data["calendar_dates"][index]).strftime("%b %d, %Y")}')
        else:
            run = 0
    start = dt.date.fromisoformat(data["calendar_dates"][0]).strftime("%b %d, %Y")
    today = dt.date.today().strftime("%b %d, %Y")
    stats = [
        ("TOTAL CONTRIBUTIONS", f"{total:,}", f"{start} - {today}", TANGERINE),
        ("CURRENT STREAK", f"{streak} days", current_range, BUTTER),
        ("LONGEST STREAK", f"{longest} days", longest_range, SAGE),
    ]
    parts = [text(48, 65, "05  /  CONSISTENCY", 12, TANGERINE, 400, "Fragment"),
             text(48, 111, "Small steps. Serious momentum.", 34, INK, 800)]
    for i, (label, value, dates, color) in enumerate(stats):
        x = 65 + i * 402
        parts.append(rect(x, 158, 360, 202, "#17191D", 16, BORDER))
        parts.append(text(x+22, 198, label, 12, MUTED, 400, "Fragment"))
        parts.append(text(x+22, 254, value, 42, color, 800))
        parts.append(text(x+22, 292, dates, 12, MUTED, 400, "Fragment"))
        parts.append(f'<path d="M{x+24} 325H{x+336}" stroke="{color}" stroke-opacity=".4" stroke-width="4" stroke-linecap="round"/>')
        if i == 1:
            parts.append('<path d="M831 219c-14 16-16 29-8 39 5 7 14 8 20 2 8-9 5-23-4-36-1 9-5 12-8 13 3-7 3-12 0-18Z" fill="#FF8A3D"/>')
            parts.append('<circle cx="841" cy="239" r="49" fill="none" stroke="#3A3327" stroke-width="4"/>')
            parts.append('<circle cx="841" cy="239" r="49" fill="none" stroke="#FFD45C" stroke-width="4" stroke-dasharray="210 100" transform="rotate(-90 841 239)" class="progress-ring"/>')
            if not static:
                parts.append('<style>.progress-ring{animation:spin 16s linear infinite}</style>')
    return card_shell(1280, 405, "".join(parts))


def render_tetris(data: dict, static: bool) -> str:
    values = (data["calendar"] + [0] * 371)[:371]
    date_values = data.get("calendar_dates", [])
    if len(date_values) != 371:
        start = dt.date.today() - dt.timedelta(days=370)
        date_values = [(start + dt.timedelta(days=index)).isoformat() for index in range(371)]
    parsed_dates = [dt.date.fromisoformat(value) for value in date_values]
    first_sunday = parsed_dates[0] - dt.timedelta(days=(parsed_dates[0].weekday() + 1) % 7)
    parts = [text(36, 44, "06  /  CONTRIBUTION TETRIS", 12, TANGERINE, 400, "Fragment"),
             text(36, 78, "A year, one day at a time.", 25, INK, 800)]
    x0, y0, cell, gap = 193, 139, 12, 4
    parts.append('<path d="M185 105H1064" stroke="#394047" stroke-width="3"/>')
    crane = ['<g class="gantry"><rect x="222" y="94" width="33" height="17" rx="5" fill="#FFD45C" stroke="#FF8A3D"/>',
             '<path d="M239 111v17m-11 0h22m-19 0v9m16-9v9m-19 0h22" stroke="#FFD45C" stroke-width="3" fill="none"/>',
             '<rect x="233" y="128" width="12" height="11" rx="2" fill="#FF8A3D" stroke="#FFD45C"/>']
    if not static:
        crane.append('<animateMotion dur="16s" repeatCount="indefinite" path="M0 0H820"/>')
    crane.append("</g>")
    parts.extend(crane)
    seen_months = set()
    for day in parsed_dates:
        if day.day == 1 and (day.year, day.month) not in seen_months:
            column = (day - first_sunday).days // 7
            parts.append(text(x0 + column * (cell + gap), 128, day.strftime("%b"), 10, MUTED, 400, "Fragment"))
            seen_months.add((day.year, day.month))
    for row, day in [(0, "Sun"), (2, "Tue"), (4, "Thu"), (6, "Sat")]:
        parts.append(text(149, y0 + row * (cell+gap) + 10, day, 9, MUTED, 400, "Fragment"))
    mask_cells = []
    for index, count in enumerate(values):
        day = parsed_dates[index]
        col = (day - first_sunday).days // 7
        row = (day.weekday() + 1) % 7
        level = 0 if count == 0 else min(5, 1 + int(math.log1p(count) / math.log(3)))
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        delay = col * .18 + row * .025
        parts.append(f'<rect class="cell cell-{col}" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{HEAT[level]}" data-date="{day.isoformat()}" data-count="{count}" style="--delay:{delay:.2f}s"><title>{day.isoformat()}: {count} contributions</title></rect>')
        mask_cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="#FFF"/>')
    if not static:
        parts.append('<defs><linearGradient id="gridSweep" x2="1"><stop stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".8"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>')
        parts.append(f'<mask id="gridSweepMask" maskUnits="userSpaceOnUse"><rect width="1280" height="310" fill="#000"/>{"".join(mask_cells)}</mask></defs>')
        parts.append(f'<rect x="{x0-180}" y="{y0}" width="180" height="{7*(cell+gap)}" fill="url(#gridSweep)" mask="url(#gridSweepMask)" opacity=".7"><animateTransform attributeName="transform" type="translate" values="0 0;1100 0" dur="4s" begin="2s" repeatCount="indefinite"/></rect>')
    busiest = max(range(len(values)), key=lambda i: values[i])
    busy_day = parsed_dates[busiest]
    col = (busy_day - first_sunday).days // 7
    row = (busy_day.weekday() + 1) % 7
    bx, by = x0 + col * 16, y0 + row * 16
    parts.append(rect(min(1034, bx-28), max(80, by-35), 115, 24, "#25282D", 7, BORDER))
    parts.append(text(min(1043, bx-20), max(97, by-19), f"{values[busiest]} contributions", 10, INK, 400, "Fragment"))
    parts.append(text(1080, 154, "LESS", 10, MUTED, 400, "Fragment"))
    for i, color in enumerate(HEAT):
        parts.append(rect(1120+i*19, 143, 13, 13, color, 3))
    parts.append(text(1240, 154, "MORE", 10, MUTED, 400, "Fragment"))
    today = dt.date.today()
    today_col = (today - first_sunday).days // 7
    today_row = (today.weekday() + 1) % 7
    parts.append(f'<circle cx="{x0+today_col*(cell+gap)+cell/2}" cy="{y0+today_row*(cell+gap)+cell/2}" r="5" fill="#FF8A3D" class="today-dot"/>')
    parts.append(text(1124, 221, "today", 10, MUTED, 400, "Fragment"))
    if not static:
        parts.append('<style>.cell{transform-box:fill-box;transform-origin:center;opacity:.1;animation:drop 16s cubic-bezier(.18,.75,.35,1) var(--delay) infinite}.today-dot{animation:glow 1.4s ease-in-out infinite}@keyframes drop{0%{opacity:0;transform:translateY(-150px) scale(.5)}8%{opacity:1;transform:translateY(5px) scale(1.05)}10%,80%{opacity:1;transform:translateY(0) scale(1)}93%{opacity:0;transform:scale(1.6)}100%{opacity:0;transform:scale(.2)}}@media(prefers-reduced-motion:reduce){.cell{opacity:1!important;transform:none!important}}</style>')
        parts.append('<path d="M185 90H1064" stroke="#FFD45C" stroke-width="2" opacity=".8"/>')
    return card_shell(1280, 310, "".join(parts))


def render_activity(data: dict, static: bool) -> str:
    values = data["recent"][-60:]
    if len(values) < 60:
        values = [0] * (60 - len(values)) + values
    parts = [text(36, 51, "07  /  LAST 60 DAYS", 12, BUTTER, 400, "Fragment"),
             text(36, 88, "Momentum has a shape.", 28, INK, 800)]
    baseline, max_value = 320, max(values) or 1
    points = []
    for index, value in enumerate(values):
        x = 66 + index * 19
        y = baseline - 26 - (math.log1p(value) / math.log1p(max_value)) * 150
        points.append((x, y, value))
    parts.append('<path d="M50 329H1225 M50 285H1225 M50 241H1225 M50 197H1225" stroke="#26292E" stroke-width="1"/>')
    for index in range(0, 60, 5):
        x = 66 + index * 19
        parts.append(f'<path d="M{x} 175v158" stroke="#26292E" stroke-width="1" stroke-dasharray="2 7"/>')
    roof = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in points)
    parts.append(f'<polyline class="activity-line" points="{roof}" fill="none" stroke="#FFD45C" stroke-width="4" stroke-linejoin="round"/>')
    # 3D ribbon face and roof facets follow actual daily activity.
    face = " ".join(f"{x:.1f},{y+20:.1f}" for x, y, _ in reversed(points))
    parts.append(f'<polygon points="{roof} {face}" fill="url(#activityFace)" opacity=".34"/>')
    for index, (x, y, value) in enumerate(points):
        depth = min(30, value * 2)
        parts.append(f'<path d="M{x:.1f} {y:.1f}l9 5v{depth}l-9 -5Z" fill="#D95F24" opacity=".75"/>')
        if index % 4 == 0:
            parts.append(f'<path d="M{x:.1f} {y:.1f}l9 5" stroke="{BUTTER}" stroke-width="3" opacity=".8"/>')
    peak_x, peak_y, peak_value = max(points, key=lambda point: point[2])
    parts.append(f'<circle cx="{peak_x}" cy="{peak_y}" r="7" fill="{TANGERINE}" stroke="{INK}" stroke-width="2"/>')
    parts.append(rect(min(1080, peak_x+15), max(110, peak_y-42), 124, 26, "#292318", 8, "#604520"))
    parts.append(text(min(1090, peak_x+24), max(128, peak_y-25), f"PEAK / {peak_value} commits", 10, BUTTER, 400, "Fragment"))
    if not static:
        parts.append(f'<circle r="5" fill="{INK}" stroke="{TANGERINE}" stroke-width="3"><animateMotion dur="8s" repeatCount="indefinite" path="M{points[0][0]} {points[0][1]} ' + " ".join(f"L{x} {y}" for x, y, _ in points[1:]) + '"/></circle>')
        parts.append('<style>.activity-line{stroke-dasharray:2400;stroke-dashoffset:2400;animation:draw 3.5s ease-out forwards}@keyframes draw{to{stroke-dashoffset:0}}@media(prefers-reduced-motion:reduce){.activity-line{stroke-dashoffset:0!important}}</style>')
    return card_shell(1280, 370, "".join(parts))


def render_trophies(data: dict, static: bool) -> str:
    entries = [
        ("COMMITS", data["commits"], 1000),
        ("STARS", data["stars"], 100),
        ("PULL REQUESTS", data["prs"], 50),
        ("REPOSITORIES", data["repos"], 30),
        ("FOLLOWERS", data["followers"], 100),
        ("ISSUES", data["issues"], 25),
        ("YEARS", data["age_years"], 5),
    ]
    rank_names = ["B", "B+", "A-", "A", "A+", "S"]
    metal = {"gold": "url(#gold)", "silver": "url(#silver)", "bronze": "url(#bronze)"}
    parts = [text(40, 53, "08  /  TROPHY CABINET", 12, BUTTER, 400, "Fragment"),
             text(40, 91, "Earned, not borrowed.", 29, INK, 800)]
    for index, (label, value, goal) in enumerate(entries):
        ratio = value / max(goal, 1)
        rank_index = min(5, int(ratio * 5))
        rank_name = rank_names[rank_index]
        metal_name = "gold" if ratio >= .8 else ("silver" if ratio >= .4 else "bronze")
        x = 71 + index * 170
        y = 178
        parts.append(f'<ellipse cx="{x+53}" cy="350" rx="58" ry="12" fill="#000" opacity=".35"/>')
        parts.append(f'<path d="M{x+10} 310h86l-9 38h-68Z" fill="#34363A" stroke="#5C6067"/>')
        parts.append(f'<path d="M{x} 348h106v14H{x}Z" fill="#26292E" stroke="#5C6067"/>')
        parts.append(f'<g class="trophy-move-{index}"><path d="M{x+31} 149h45v40c0 26-9 42-22 42s-23-16-23-42Z" fill="{metal[metal_name]}" stroke="#FFE6A5"/>')
        parts.append(f'<path d="M{x+31} 162h-21v19c0 18 10 27 25 25m41-44h21v19c0 18-10 27-25 25" fill="none" stroke="{metal[metal_name]}" stroke-width="9"/>')
        parts.append(f'<path d="M{x+53} 229v14m-19 0h38v10h-38Z" fill="{metal[metal_name]}"/>')
        parts.append(f'<text x="{x+53}" y="202" fill="#59401B" text-anchor="middle" font-family="Fragment" font-size="12" font-weight="400">{rank_name}</text></g>')
        parts.append(text(x+53, 295, f"{value:,}", 21, INK, 800, attrs='text-anchor="middle"'))
        parts.append(text(x+53, 384, label, 9, MUTED, 400, "Fragment", 'text-anchor="middle"'))
        parts.append(rect(x+12, 396, 82, 5, "#303237", 2))
        parts.append(rect(x+12, 396, 82*min(1, ratio), 5, {"gold": BUTTER, "silver": "#D4D9DD", "bronze": TANGERINE}[metal_name], 2))
        parts.append(text(x+53, 422, f"{min(100, int(value*100/max(goal, 1)))}% of {goal}", 9, MUTED, 400, "Fragment", 'text-anchor="middle"'))
        if not static:
            parts.append(f'<style>.trophy-move-{index}{{transform-origin:{x+53}px 229px;animation:bob {3+index*.17}s ease-in-out infinite}}</style>')
    return card_shell(1280, 445, "".join(parts))





def render_achievements(certifications: list[dict[str, str]], static: bool) -> str:
    glyphs = [
        "M8 3v5m8-5v5M6 8h12v12H6Zm3 4h6m-6 3h6",
        "M12 3 4 7v10l8 4 8-4V7Zm-8 4 8 4 8-4M12 11v10",
        "M12 3v18M3 12h18M5 5l14 14M19 5 5 19",
        "M12 3 15 9l7 3-7 3-3 7-3-7-7-3 7-3Z",
        "M5 5h14v14H5Zm3 4h8m-8 4h5",
        "M12 3 21 8v8l-9 5-9-5V8Z",
    ]
    parts = [text(40, 54, "09  /  LICENSES & CERTIFICATIONS", 12, BLUSH, 400, "Fragment"),
             text(40, 94, "Proof of the work. Always learning.", 30, INK, 800)]
    float_styles = [
        "@keyframes certificate-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}",
        "@media(prefers-reduced-motion:reduce){.achievement{animation:none!important}}",
    ]
    for index, certificate in enumerate(certifications[:6]):
        col, row = index % 3, index // 3
        x, y = 74 + col * 395, 162 + row * 150
        color = COLORS[index % len(COLORS)]
        points = " ".join(
            f"{x + 60 + math.cos(math.radians(i*60-30))*48:.1f},"
            f"{y + 3 + math.sin(math.radians(i*60-30))*48:.1f}" for i in range(6)
        )
        name = fit_text(certificate["name"], 238, 15, 700)
        parts.append(f'<a href="{esc(LINKEDIN_CERTIFICATIONS)}" target="_blank"><g class="achievement achievement-{index}">')
        parts.append(f'<title>{esc(certificate["name"])} — {esc(certificate["issuer"])}</title>')
        parts.append(f'<polygon points="{points}" fill="#1B1D20" stroke="{color}" stroke-width="2"/>')
        parts.append(f'<path d="{glyphs[index]}" transform="translate({x+43} {y-15}) scale(1.45)" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>')
        parts.append(text(x+124, y-4, name, 15, INK, 700))
        parts.append(text(x+124, y+22, certificate["issuer"], 11, MUTED, 400, "Fragment"))
        parts.append(rect(x+124, y+38, 78, 23, color, 11))
        parts.append(text(x+163, y+54, "CERTIFIED", 9, BG, 700, "Fragment", 'text-anchor="middle"'))
        parts.append("</g></a>")
        if not static:
            float_styles.append(
                f".achievement-{index}{{animation:certificate-float {4+index*.3}s "
                f"ease-in-out {index*.18}s infinite}}"
            )
    if not static:
        parts.append(f'<style>{"".join(float_styles)}</style>')
    parts.append(text(1095, 54, "LINKEDIN", 10, BLUSH, 400, "Fragment"))
    return card_shell(1280, 420, "".join(parts))


def render_competitive_platform(name: str, slug: str, color: str,
                                stats: dict, icons: dict, static: bool) -> str:
    parts = [
        rect(8, 8, 276, 185, color, 16),
        icon(slug, 226, 20, 42, icons, BG, .15),
        text(24, 49, name, 23, BG, 800),
        text(24, 75, f"@{stats['handle']}", 12, BG, 500, "Fragment"),
        text(24, 112, "PUBLIC PROFILE", 10, BG, 400, "Fragment"),
        text(24, 143, fit_text(stats["primary"], 244, 18, 700), 18, BG, 700),
        text(24, 168, fit_text(stats["secondary"], 244, 11), 11, BG, 500),
    ]
    if not static:
        parts.append('<style>.profile-card{animation:bob 4.5s ease-in-out infinite}</style>')
        parts = [f'<g class="profile-card">{"".join(parts)}</g>']
    return card_shell(292, 201, "".join(parts))


def project_data(data: dict) -> list[dict]:
    colors = [TANGERINE, BLUSH, SAGE, BUTTER]
    projects = []
    fallback_descriptions = [
        "An AI-powered news reporting workflow.",
        "Automation to simplify everyday gym operations.",
        "A focused space for notes and ideas.",
        "An AI agent for planning project work.",
    ]
    for index, url in enumerate(PROJECT_URLS):
        name = urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1]
        repo = next((item for item in data["projects"] if item.get("name", "").lower() == name.lower()), None)
        readme_description = data.get("readme_summaries", {}).get(name.lower(), "")
        description = (repo or {}).get("description") or readme_description or fallback_descriptions[index]
        projects.append({
            "name": (repo or {}).get("name", name),
            "description": description,
            "description_sample": not bool((repo or {}).get("description") or readme_description),
            "language": ((repo or {}).get("primaryLanguage") or {}).get("name", ["Python", "Python", "TypeScript", "Python"][index]),
            "url": (repo or {}).get("url", url),
            "topics": [node["topic"]["name"] for node in (repo or {}).get("repositoryTopics", {}).get("nodes", [])],
            "private": (repo or {}).get("isPrivate", False),
        })
    return projects


def render_project_card(project: dict, index: int, icons: dict) -> str:
    colors = [TANGERINE, BLUSH, SAGE, BUTTER]
    x, y = 18, 18
    parts = [rect(x, y, 594, 132, colors[index], 15)]
    parts.append(text(x+20, y+38, project["name"][:31], 21, BG, 800))
    parts.append(rect(x+485, y+16, 86, 22, "#0F1012", 11, attrs='opacity=".13"'))
    parts.append(text(x+528, y+31, "PRIVATE" if project["private"] else "PUBLIC", 9, BG, 400, "Fragment", 'text-anchor="middle"'))
    description = fit_text(project["description"], 550, 13)
    parts.append(text(x+20, y+66, description, 13, BG, 500))
    parts.append(rect(x+20, y+88, max(66, len(project["language"])*7+20), 24, "#0F1012", 12, attrs='opacity=".13"'))
    parts.append(text(x+30, y+105, project["language"], 10, BG, 700, "Fragment"))
    topic_icons = {
        "python": "python", "llm": "openai", "ai": "openai",
        "automation": "n8n", "jupyter-notebook": "jupyter",
        "notebook": "jupyter", "langchain": "langchain", "n8n": "n8n",
        "generative-ai": "openai", "agent": "langchain",
    }
    topics = project["topics"][:3]
    slugs = [topic_icons.get(topic.lower(), topic.lower().replace(" ", "").replace("-", ""))
             for topic in topics]
    slugs = [slug for slug in slugs if slug in icons]
    if not slugs:
        slugs = [["python", "openai", "n8n"], ["python", "n8n"],
                 ["python", "jupyter"], ["python", "langchain"]][index]
    for topic_index, slug in enumerate(slugs[:3]):
        if slug in icons:
            parts.append(icon(slug, x+390+topic_index*28, y+86, 22, icons, BG, .78))
    if project["description_sample"]:
        parts.append(text(x+390, y+122, "INFERRED DETAILS", 8, BG, 400, "Fragment"))
    return card_shell(630, 168, "".join(parts))


def render_link_button(label: str, slug: str, url: str, index: int,
                       icons: dict, static: bool) -> str:
    parts = []
    if url:
        parts.append(f'<a href="{esc(url)}" target="_blank">')
    else:
        parts.append('<g aria-label="Email address not provided">')
    parts.append(rect(8, 8, 204, 76, "#17191D", 14, BORDER))
    parts.append(icon(slug, 24, 29, 34, icons, COLORS[index % 4]))
    parts.append(text(70, 53, label, 14, INK, 700))
    link_note = "ADD ADDRESS" if not url else ("EMAIL" if label == "Email" else "PROFILE")
    parts.append(text(70, 68, link_note, 8, MUTED, 400, "Fragment"))
    parts.append(f'<path d="M22 72H198" stroke="{COLORS[index%4]}" stroke-width="2" class="underline"/>')
    if not static:
        parts.append(f'<style>.underline{{filter:drop-shadow(0 0 4px {COLORS[index%4]});animation:glow 2s ease-in-out infinite}}</style>')
    parts.append("</a>" if url else "</g>")
    return card_shell(220, 92, "".join(parts))


def render_footer(static: bool) -> str:
    parts = [text(42, 52, "12  /  THANK YOU FOR STOPPING BY", 12, TANGERINE, 400, "Fragment"),
             text(42, 93, "Thanks for stopping by - let's build something that scales.", 23, MUTED, 400, "Fragment", 'class="footer-type"'),
             text(930, 124, "Stats refresh on schedule; platform links open profiles.", 9, MUTED, 400, "Fragment")]
    if not static:
        parts[1] = text(42, 93, "Thanks for stopping by - let's build something that scales.", 23, MUTED, 400, "Fragment", 'clip-path="url(#footerReveal)"')
        parts.append('<defs><clipPath id="footerReveal"><rect class="footer-reveal" x="38" y="58" width="0" height="48"><animate attributeName="width" from="0" to="990" dur="4s" begin=".5s" fill="freeze"/></rect></clipPath></defs>')
        parts.append('<style>@media(prefers-reduced-motion:reduce){.footer-reveal{width:990px!important}}</style>')
    return card_shell(1280, 135, "".join(parts))


def build_font_faces(svg: str, fonts: dict) -> str:
    root = ET.fromstring(svg)
    used = "".join(element.text or "" for element in root.iter()
                   if element.tag.endswith("text"))
    codepoints = {ord(char) for char in used}
    faces = {}
    for family, weight in FONT_URLS:
        source = fonts[(family, weight)]
        font = TTFont(source)
        options = subset.Options()
        options.flavor = "woff"
        options.layout_features = ["*"]
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(unicodes=codepoints)
        subsetter.subset(font)
        cmap = font.getBestCmap()
        if not cmap:
            raise RuntimeError(f"Font subset is empty for {family} {weight}")
        missing = codepoints - cmap.keys()
        if missing:
            raise RuntimeError(f"Font subset is missing text characters for {family} {weight}")
        from io import BytesIO
        output = BytesIO()
        font.flavor = "woff"
        font.save(output)
        faces[(family, weight)] = "data:font/woff;base64," + base64.b64encode(output.getvalue()).decode("ascii")
    for (family, weight), uri in faces.items():
        token = f"__{family.upper()}_{weight}__"
        svg = svg.replace(token, uri)
    return svg


def verify_svg(svg: str, path: Path) -> None:
    root = ET.fromstring(svg)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError(f"{path} is not an SVG document")
    if "<script" in svg.lower() or "javascript:" in svg.lower():
        raise ValueError(f"Unsafe active content found in {path}")
    if "url(data:font/woff;base64," not in svg:
        raise ValueError(f"Embedded WOFF fonts missing from {path}")
    for element in root.iter():
        if element.tag.endswith("image"):
            href = element.get("href") or element.get("{http://www.w3.org/1999/xlink}href", "")
            if not href.startswith("data:"):
                raise ValueError(f"External image source found in {path}")


def main() -> None:
    CARDS.mkdir(parents=True, exist_ok=True)
    icons = load_icons()
    data = load_profile_data()
    data["competitive"] = load_competitive_stats()
    avatar_uri, avatar_image = get_avatar(data)
    font_sources = {}
    for key, url in FONT_URLS.items():
        cache_path = PROFILE / ".font-cache" / url.rsplit("/", 1)[-1]
        download_font(url)
        font_sources[key] = str(cache_path)
        FONT_METRICS[key] = TTFont(str(cache_path))
    views_badge = get_views_badge()
    cards = [
        ("01-header.svg", 1280, 490, render_header(data, icons, (avatar_uri, avatar_image), views_badge, STATIC)),
        ("02-about.svg", 1280, 440, render_about(data, avatar_uri, STATIC)),
        ("03-tech-stack.svg", 1280, 480, render_stack(icons, STATIC)),
        ("04a-github-stats.svg", 630, 440, render_stats(data, STATIC)),
        ("04b-languages.svg", 630, 440, render_languages(data, STATIC)),
        ("05-streak.svg", 1280, 405, render_streak(data, STATIC)),
        ("06-contribution-tetris.svg", 1280, 310, render_tetris(data, STATIC)),
        ("07-activity.svg", 1280, 370, render_activity(data, STATIC)),
        ("08-trophies.svg", 1280, 445, render_trophies(data, STATIC)),
        ("09-achievements.svg", 1280, 420, render_achievements(CERTIFICATIONS, STATIC)),
    ]
    competitive_platforms = [
        ("LeetCode", "leetcode", TANGERINE),
        ("CodeChef", "codechef", BLUSH),
        ("GeeksforGeeks", "geeksforgeeks", SAGE),
        ("HackerRank", "hackerrank", BUTTER),
    ]
    for name, slug, color in competitive_platforms:
        cards.append((
            f"10-competitive-{slug}.svg", 292, 201,
            render_competitive_platform(
                name, slug, color, data["competitive"]["platforms"][name], icons, STATIC
            ),
        ))
    for index, project in enumerate(project_data(data), start=1):
        cards.append((f"11-project-{index}.svg", 630, 168,
                      render_project_card(project, index-1, icons)))
    link_cards = [
        ("GitHub", "github", PLATFORM_URLS["GitHub"]),
        ("LinkedIn", "linkedin", LINKEDIN),
        ("Email", "gmail", f"mailto:{EMAIL}" if EMAIL else ""),
        ("LeetCode", "leetcode", PLATFORM_URLS["LeetCode"]),
        ("CodeChef", "codechef", PLATFORM_URLS["CodeChef"]),
        ("GeeksforGeeks", "geeksforgeeks", PLATFORM_URLS["GeeksforGeeks"]),
        ("HackerRank", "hackerrank", PLATFORM_URLS["HackerRank"]),
    ]
    for index, (label, slug, url) in enumerate(link_cards):
        cards.append((f"12-link-{index+1}.svg", 220, 92,
                      render_link_button(label, slug, url, index, icons, STATIC)))
    cards.append(("13-footer.svg", 1280, 135, render_footer(STATIC)))
    obsolete_card = CARDS / "12-links.svg"
    if obsolete_card.exists():
        obsolete_card.unlink()
    obsolete_projects = CARDS / "11-projects.svg"
    if obsolete_projects.exists():
        obsolete_projects.unlink()
    obsolete_competitive_card = CARDS / "10-competitive-programming.svg"
    if obsolete_competitive_card.exists():
        obsolete_competitive_card.unlink()
    for filename, width, height, svg in cards:
        path = CARDS / filename
        svg = build_font_faces(svg, font_sources)
        verify_svg(svg, path)
        path.write_text(svg + "\n")
        print(f"Wrote {path.relative_to(ROOT)} ({width}x{height})")


if __name__ == "__main__":
    main()
