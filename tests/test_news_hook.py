import yaml

from site_hooks import news


def test_footer_social_uses_the_public_social_catalog() -> None:
	"""Keep the native footer and Press page on the same club accounts."""
	social = yaml.safe_load(news.footer_config())["extra"]["social"]

	assert social == [
		{
			"icon": "fontawesome/brands/instagram",
			"link": "https://www.instagram.com/niltc/",
			"name": "Instagram",
		},
		{
			"icon": "fontawesome/brands/facebook-f",
			"link": "https://www.facebook.com/NILTC",
			"name": "Facebook",
		},
	]
