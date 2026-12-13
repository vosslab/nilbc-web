---
title: Visit
---

# Visit

Choose a show below.

<aside class="matchstick-note" markdown="1">

![](../assets/images/brand/matchstick_portrait.webp){ width="262" height="485" }

**[Matchstick](../matchstick/index.md)**
Before you go, ask the host about show hours, parking, admission, and accessibility. On my map,
the parking spots have room for wings.

</aside>

Browse [Past shows](past-shows.md), the [Library map](library-map.md), and [Show gallery](gallery.md).
First visit? Read the [visitor guide](visiting.md).
Looking for a particular kind of model? Explore [the worlds we build](../builds/index.md). For a
winter scene, start with [Holiday builds](../builds/holiday.md). For a host town, start with the
[library show map](library-map.md).

<div>
<search class="nearby-shows" data-nearby-shows hidden>
  <details>
  <summary id="nearby-shows-title">Find a show near you by ZIP code</summary>
  <p id="nearby-shows-help">
    Find dated shows with a mapped venue within 10 miles. Results list any membership
    requirements. Distances are straight-line estimates from a point in your ZIP area.
    Your ZIP stays in your browser.
  </p>
  <form
    class="nearby-shows__form"
    data-nearby-shows-form
    data-zip-index="../assets/data/zip_centroids.csv"
    aria-labelledby="nearby-shows-title"
  >
    <label class="nearby-shows__label" for="nearby-zip">U.S. ZIP code</label>
    <div class="nearby-shows__controls">
      <input
        class="nearby-shows__input"
        id="nearby-zip"
        name="zip"
        type="text"
        autocomplete="postal-code"
        inputmode="numeric"
        enterkeyhint="search"
        autocapitalize="none"
        autocorrect="off"
        spellcheck="false"
        pattern="[0-9]{5}"
        maxlength="5"
        required
        aria-describedby="nearby-shows-help"
      >
      <button class="nearby-shows__submit" type="submit">Find nearby shows</button>
      <button class="nearby-shows__clear" type="button" data-nearby-shows-clear hidden>
        Show all upcoming shows
      </button>
    </div>
    <p class="nearby-shows__status" data-nearby-shows-status role="status"></p>
  </form>
  <ol class="nearby-shows__results" data-nearby-shows-results aria-label="Nearby shows" hidden></ol>
  </details>
</search>
</div>

<!-- upcoming-shows -->
