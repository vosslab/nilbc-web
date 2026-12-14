"""Arrange authored show Markdown and catalog data into an individual show record."""

from html import escape
import re

from site_hooks.calendar_exports import CalendarExport


def _take_div(markdown: str, class_name: str) -> tuple[str, str]:
	"""Extract the contents of a known authoring wrapper, preserving nested markup."""
	opening = re.search(rf'<div class="{class_name}"[^>]*>', markdown)
	if opening is None:
		return "", markdown
	depth = 1
	for tag in re.finditer(r"</?div\b[^>]*>", markdown[opening.end():]):
		depth += -1 if tag.group().startswith("</") else 1
		if depth == 0:
			end = opening.end()
			return markdown[end:end + tag.start()].strip(), markdown[:opening.start()] + markdown[end + tag.end():]
	raise ValueError(f"Unclosed {class_name} div on a show page")


def _visible_content(source: str) -> str:
	"""Remove source-only comments before deciding whether to render a section."""
	return re.sub(r"<!--.*?-->", "", source, flags=re.DOTALL).strip()


def _schedule_html(calendar: str, export: CalendarExport | None) -> str:
	"""Keep the visual calendar and import links together in the show details box."""
	sections = []
	if calendar:
		sections.append(f'<details class="show-record__calendar"><summary>Show calendar</summary>\n{calendar}\n</details>')
	if export is not None:
		asset = escape(export.asset_path)
		links = [f'<a href="../../{asset}" download>Download calendar file (.ics)</a>']
		links.extend(f'<a href="{escape(url)}">{escape(label)}</a>' for label, url in export.google_links)
		sections.append(f'<div class="show-record__calendar-links" role="group" aria-label="Add to calendar">'
			f'{" ".join(links)}</div>')
	return f'<div class="show-record__schedule">{"".join(sections)}</div>' if sections else ""


def show_record_markdown(markdown: str, venue: str, calendar: str, export: CalendarExport | None) -> str:
	"""Build the infobox while keeping the article, credits, and anchors in Markdown."""
	# Calendar blocks can occur beside the photo or later in an older article.
	markdown = re.sub(r"<!-- BEGIN GENERATED: show-calendar -->.*?<!-- END GENERATED: show-calendar -->",
		"", markdown, flags=re.DOTALL)
	header, marker, remainder = markdown.partition('<div class="show-intro"')
	intro, story = _take_div(marker + remainder, "show-intro")
	if not intro:
		raise ValueError("Show page needs a show-intro div")
	facts, remaining_intro = _take_div(intro, "show-intro__facts")
	media, other_intro = _take_div(remaining_intro, "show-intro__media")
	media = _visible_content(media)
	story = _visible_content(other_intro + "\n\n" + story)
	story = re.sub(r"^## External links\s*\Z", "", story, flags=re.MULTILINE).strip()
	paragraphs = facts.split("\n\n")
	facts = "\n\n".join(p for p in paragraphs if not p or f">{escape(p.strip())}</p>" not in venue)

	sections = [header.strip(), '<div class="show-record" markdown="1">']
	if media:
		sections.append(f'<div class="show-intro__media">\n{media}\n</div>')
	sections.extend((
		'<section class="show-infobox" aria-labelledby="show-details-title" markdown="1">',
		'<h2 id="show-details-title">Show details</h2>',
		f'<div class="show-intro__facts" markdown="1">\n\n{facts}\n\n</div>',
	))
	schedule = _schedule_html(calendar, export)
	if schedule:
		sections.append(schedule)
	sections.extend((venue, "</section>"))
	if story:
		sections.append(f'<div class="show-record__story" markdown="1">\n\n{story}\n\n</div>')
	sections.append("</div>")
	return "\n\n".join(sections)
