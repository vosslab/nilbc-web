"""Resolve stable display colors from the site's checked-in palette assignments."""

import dataclasses
import itertools
import pathlib
import re

import shapely
import yaml

import show_layouts.model


SCHEMES = ("lego", "rainbow", "roger")
PALETTE_PATH = pathlib.Path(__file__).resolve().parents[1] / "data/show_layout_palettes.yml"
UNCOLORED = "#f4f4f4"  # Planner classic white for shared or uncolored table surfaces.
LEGO_FAMILIES = (
	("classic-blue", "dark-blue"), ("classic-green", "bright-green"), ("classic-white", "light-bley"),
)


def _neighbors(layout: show_layouts.model.Layout) -> tuple[list[set[int]], list[set[int]]]:
	"""Find shared boundaries and point contacts on real table surfaces."""
	tables = shapely.union_all([shapely.Polygon(table) for table in layout.tables])
	regions = []
	for display in layout.displays:
		shape = shapely.union_all([shapely.Polygon(area) for area in display.areas])
		# Clipping a bounding rectangle can leave stray points or lines on another table.
		regions.append(shapely.union_all([part for part in shapely.get_parts(shape.intersection(tables))
			if part.area > 0]))
	edges = [set() for _ in regions]
	touches = [set() for _ in regions]
	for i, j in itertools.combinations(range(len(regions)), 2):
		contact = regions[i].intersection(regions[j])
		if contact.is_empty:
			continue
		if contact.area > 1e-8:
			names = (layout.displays[i].member, layout.displays[j].member)
			raise ValueError(f"{layout.title}: display areas overlap on a table: {', '.join(names)}")
		touches[i].add(j)
		touches[j].add(i)
		if contact.length > 0:
			edges[i].add(j)
			edges[j].add(i)
	return edges, touches


def _color_graph(
	graph: list[set[int]], options: list[list[int]], edges: list[set[int]] | None = None,
	allow_repeats: bool = False,
) -> list[int] | None:
	"""Try preferred colors first, backtracking from the most constrained unpainted display."""
	colors: dict[int, int] = {}

	def priority(node: int) -> tuple[int, int]:
		used = {colors[n] for n in graph[node] if n in colors}
		return len(used), len(graph[node])

	def assign() -> bool:
		if len(colors) == len(graph):
			return True
		node = max((i for i in range(len(graph)) if i not in colors), key=priority)
		taken = [colors[n] for n in graph[node] if n in colors]
		candidates = [c for c in options[node] if allow_repeats or c not in taken]
		if edges is not None:
			edge_families = [colors[n] // 2 for n in edges[node] if n in colors]
			candidates.sort(key=lambda c: (taken.count(c), edge_families.count(c // 2)))
		elif allow_repeats:
			candidates.sort(key=taken.count)
		for color in candidates:
			colors[node] = color
			if assign():
				return True
			del colors[node]
		return False

	if not assign():
		return None
	return [colors[i] for i in range(len(graph))]


@dataclasses.dataclass(frozen=True)
class Palette:
	name: str
	colors: dict[str, str]
	swatches: tuple[str, ...]

	def fill(self, member: str, variant: int, roger_color: str | None) -> str:
		"""Return the color for one mapped display, including a drawing-specific CAD swatch."""
		key = member if variant == 1 else f"{member}/{variant}"
		if key not in self.colors:
			raise ValueError(f"Add a color assignment for {key!r} in show_layout_palettes.yml")
		if self.name == "roger" and roger_color is not None:
			return UNCOLORED if roger_color == "uncolored" else roger_color
		return self.colors[key]

	def fills(self, layout: show_layouts.model.Layout) -> tuple[str, ...]:
		"""Separate adjacent displays, preserving Roger's colors in the source-based scheme."""
		base = tuple(self.fill(d.member, d.variant, d.roger_color) for d in layout.displays)
		if self.name == "roger":
			return base
		preferred = [self.swatches.index(color) for color in base]
		edges, touches = _neighbors(layout)
		graphs = [touches, edges] if touches != edges else [edges]
		all_swatches = [sorted(range(len(self.swatches)), key=lambda c: c != p) for p in preferred]
		if self.name == "lego":
			family_options = [list(dict.fromkeys(c // 2 for c in row)) for row in all_swatches]
			for graph in graphs:
				families = _color_graph(graph, family_options)
				if families is None:
					continue
				# Four displays can meet at a corner. Separate the diagonals using two shades.
				shades = []
				for family, preference in zip(families, preferred, strict=True):
					shade = preference % 2
					shades.append([2 * family + shade, 2 * family + 1 - shade])
				colors = _color_graph(touches, shades) or [row[0] for row in shades]
				return tuple(self.swatches[c] for c in colors)
		similar_edges = edges if self.name == "lego" else None
		for graph in graphs:
			colors = _color_graph(graph, all_swatches, similar_edges)
			if colors is not None:
				return tuple(self.swatches[c] for c in colors)
		# A single display can occupy several islands, creating a nonplanar adjacency graph.
		colors = _color_graph(edges, all_swatches, similar_edges, allow_repeats=True)
		return tuple(self.swatches[c] for c in colors)


def load_palette(path: pathlib.Path = PALETTE_PATH, scheme: str | None = None) -> Palette:
	"""Load the configured public scheme or an explicitly requested preview scheme."""
	data = yaml.safe_load(path.read_text(encoding="utf-8"))
	name = data["default"] if scheme is None else scheme
	if name not in SCHEMES:
		raise ValueError(f"{path}: unknown scheme {name!r}; choose from {', '.join(SCHEMES)}")
	colors = {}
	for key, choices in data["members"].items():
		swatch = choices[name]
		if name == "roger":
			color = UNCOLORED if swatch == "uncolored" else swatch
		else:
			if swatch not in data[name]:
				raise ValueError(f"{path}: unknown {name} swatch {swatch!r} for {key!r}")
			color = data[name][swatch]
		if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
			raise ValueError(f"{path}: invalid {name} color for {key!r}: {color!r}")
		colors[key] = color
	swatches = tuple(dict.fromkeys(colors.values()))
	if name == "lego":
		swatches = tuple(data["lego"][key] for family in LEGO_FAMILIES for key in family)
	elif name == "rainbow":
		swatches = tuple(data["rainbow"].values())
	return Palette(name, colors, swatches)
