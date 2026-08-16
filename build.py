from html import escape
from html.parser import HTMLParser
from pathlib import Path
import shutil


ROOT = Path(__file__).parent
ISSUES = ROOT / "issues"
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "dist"
INDEX_TEMPLATE = ROOT / "templates" / "index.html"


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "title":
            self.in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.parts.append(data)


def page_title(path: Path) -> str:
    parser = TitleParser()
    parser.feed(path.read_text(encoding="utf-8"))
    title = " ".join("".join(parser.parts).split())
    return title or path.stem.replace("-", " ").replace("_", " ").title()


def issue_title(path: Path) -> str:
    name = path.name.replace("-", " ").replace("_", " ").title()
    return name if name.lower().startswith("issue ") else f"Issue {name}"


def build_index() -> str:
    sections = []
    if ISSUES.exists():
        issue_directories = sorted(
            (path for path in ISSUES.iterdir() if path.is_dir()), reverse=True
        )
        for issue in issue_directories:
            links = []
            for page in sorted(issue.glob("*.html")):
                href = page.relative_to(ROOT).as_posix()
                links.append(
                    f'      <li><a href="{escape(href, quote=True)}">'
                    f"{escape(page_title(page))}</a></li>"
                )
            if links:
                sections.append(
                    f"    <section>\n"
                    f"      <h2>{escape(issue_title(issue))}</h2>\n"
                    f"      <ul>\n{'\n'.join(links)}\n      </ul>\n"
                    f"    </section>"
                )

    content = "\n".join(sections) or "    <p>No issues yet.</p>"
    template = INDEX_TEMPLATE.read_text(encoding="utf-8")
    return template.replace("{{ content }}", content)


def main() -> None:
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()

    if ISSUES.exists():
        shutil.copytree(ISSUES, OUTPUT / "issues")
    if ASSETS.exists():
        shutil.copytree(ASSETS, OUTPUT / "assets")

    (OUTPUT / "index.html").write_text(build_index(), encoding="utf-8")
    print(f"Built {OUTPUT}")


if __name__ == "__main__":
    main()
