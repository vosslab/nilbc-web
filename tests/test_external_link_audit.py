"""Verify the audit can recover a missing page from a usable Wayback replay."""

import email.message
import io
import json
import pathlib
import runpy
import sys
import urllib.error
import urllib.parse

import pytest


def test_audit_recovers_soft_404_and_keeps_blocked_links_distinct(
	tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture,
) -> None:
	root = pathlib.Path(__file__).resolve().parents[1]
	audit = runpy.run_path(str(root / "devel" / "check_external_links.py"))
	broken = "https://example.org/article?q=1"
	blocked = "https://example.org/restricted"
	replay_path = f"web.archive.org/web/20101008120000/{broken}"
	replay = f"https://{replay_path}"
	(tmp_path / "index.html").write_text(
		'<a href="#toc">On the page</a>'
		f'<a href="{broken}#venue">Article</a>'
		f'<a href="{blocked}">Restricted article</a>',
		encoding="utf-8",
	)
	subpage = tmp_path / "shows"
	subpage.mkdir()
	(subpage / "index.html").write_text(f'<a href="{broken}">Article without fragment</a>', encoding="utf-8")
	requests: list[str] = []

	def fake_open(url: str) -> io.BytesIO:
		requests.append(url)
		if url == blocked:
			raise urllib.error.HTTPError(url, 403, "Forbidden", None, None)
		if url == broken:
			body = b"<h1>Oops! That page can&rsquo;t be found.</h1>"
		elif url == replay:
			body = b"<title>Festival listing</title>"
		else:
			api = audit["WAYBACK_API"]
			assert url == f"{api}?{urllib.parse.urlencode({'url': broken})}"
			body = json.dumps({
				"archived_snapshots": {"closest": {"available": True, "url": f"http://{replay_path}"}}
			}).encode()
		response = io.BytesIO(body)
		response.geturl = lambda: url
		response.status = 200
		response.headers = email.message.Message()
		response.headers["Content-Type"] = "text/html; charset=utf-8"
		return response

	main = audit["main"]
	monkeypatch.setitem(main.__globals__, "open_url", fake_open)
	monkeypatch.setattr(sys, "argv", ["check_external_links.py", "--site-dir", str(tmp_path)])
	assert main() == 1
	output = capsys.readouterr().out
	assert requests.count(broken) == 1
	assert f"BROKEN {broken}" in output
	assert "From: index.html\n  From: shows/index.html" in output
	assert f"Wayback replacement: {replay}#venue" in output
	assert f"UNVERIFIED {blocked}" in output
