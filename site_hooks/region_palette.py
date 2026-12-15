"""Shared paper and slate fills for the club's Chicagoland regions."""

NEUTRAL_REGION_COLORS = ("#d6cbb8", "#595449")
REGION_COLORS = {
	"McHenry County": ("#bde7c5", "#3c593e"),
	"North Suburbs": ("#b7ddd8", "#277877"),
	"Northwest Suburbs": ("#f0d493", "#876824"),
	"Kane County": ("#d9cce9", "#594574"),
	"Near West Suburbs": ("#eea4a1", "#974337"),
	"Far West Suburbs": ("#8ac69f", "#317452"),
	"Kendall County": ("#faedbd", "#82772a"),
	"Southwest Suburbs": ("#a4cfe6", "#346d92"),
	"South Suburbs": ("#bba4df", "#8054a1"),
	"Chicago": ("#a5b0ba", "#303947"),
}

# Like the Year column, the archive uses light fills with black text in both themes.
ARCHIVE_REGION_COLORS = {
	**{name: light for name, (light, dark) in REGION_COLORS.items()},
	"Michigan": "#9fb3ed",
	"Nebraska": "#f6bd91",
	"Northern Illinois": "#d3e79e",
	"Ohio": "#efbfd9",
	"Wisconsin": "#8ed6cd",
}
