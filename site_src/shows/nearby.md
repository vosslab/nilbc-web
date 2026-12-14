---
title: Find a show near you by ZIP code
description: Find upcoming Northern Illinois Brick Club shows within 10 miles of your ZIP code.
---

# Find a show near you by ZIP code { #nearby-shows-title }

<div>
<search class="nearby-shows" data-nearby-shows hidden>
  <form
    class="nearby-shows__form"
    data-nearby-shows-form
    data-zip-index="../../assets/data/zip_centroids.csv"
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
      <button class="nearby-shows__submit" type="submit">Find shows</button>
    </div>
    <p class="nearby-shows__help" id="nearby-shows-help">
      Enter five digits to find shows within 10 miles in a straight line. Your ZIP stays in your browser.
    </p>
    <p class="nearby-shows__status" data-nearby-shows-status role="status"></p>
    <button class="nearby-shows__clear" type="button" data-nearby-shows-clear hidden>Clear search</button>
  </form>
</search>
<noscript><p><a href="../">Browse all upcoming shows</a></p></noscript>
<section class="upcoming-shows" data-nearby-shows-results aria-labelledby="nearby-shows-results-title" hidden>
  <h2 id="nearby-shows-results-title">Nearby shows</h2>
  <div class="upcoming-shows__cards" data-nearby-shows-grid></div>
</section>
<!-- upcoming-show-cards -->
</div>
