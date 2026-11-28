---
title: Visit
---

# Visit

Find a public club display, then check the host's visitor details before you go.

<div>
<search class="nearby-shows" data-nearby-shows hidden>
  <h2 id="nearby-shows-title">Find a show near you</h2>
  <p id="nearby-shows-help">
    Find confirmed public shows within 10 miles of your ZIP code. Distances are straight-line
    estimates from its Census location. Your ZIP stays in your browser.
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
</search>
</div>

<!-- upcoming-shows -->

Every host sets its own visitor hours, parking, and access policies. Check the venue website before traveling.
