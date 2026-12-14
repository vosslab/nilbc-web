const nearbySection = document.querySelector("[data-nearby-shows]");
const cardsTemplate = document.querySelector("template[data-nearby-shows-cards]");
const results = document.querySelector("[data-nearby-shows-results]");

if (nearbySection && cardsTemplate && results) {
  const form = nearbySection.querySelector("[data-nearby-shows-form]");
  const input = form?.querySelector("#nearby-zip");
  const clearButton = nearbySection.querySelector("[data-nearby-shows-clear]");
  const status = nearbySection.querySelector("[data-nearby-shows-status]");
  const grid = results.querySelector("[data-nearby-shows-grid]");

  if (form && input && clearButton && status && grid) {
    const cards = [...cardsTemplate.content.querySelectorAll(".upcoming-show")];
    const locatedShows = cards.flatMap((card) => {
      const latitude = Number(card.dataset.showLat);
      const longitude = Number(card.dataset.showLon);
      if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) return [];
      return [{ card, latitude, longitude }];
    });
    let zipCentroids;
    let zipCentroidsRequest;
    let searchNumber = 0;

    function clearResults() {
      grid.replaceChildren();
      results.hidden = true;
      clearButton.hidden = true;
    }

    function distanceInMiles(latitudeA, longitudeA, latitudeB, longitudeB) {
      const toRadians = (degrees) => (degrees * Math.PI) / 180;
      const earthRadiusMiles = 3958.8;
      const latitudeDifference = toRadians(latitudeB - latitudeA);
      const longitudeDifference = toRadians(longitudeB - longitudeA);
      const haversine =
        Math.sin(latitudeDifference / 2) ** 2 +
        Math.cos(toRadians(latitudeA)) *
          Math.cos(toRadians(latitudeB)) *
          Math.sin(longitudeDifference / 2) ** 2;
      return 2 * earthRadiusMiles * Math.asin(Math.sqrt(haversine));
    }

    async function getZipCentroids() {
      if (zipCentroids) return zipCentroids;
      if (zipCentroidsRequest) return zipCentroidsRequest;

      zipCentroidsRequest = (async () => {
        const indexUrl = new URL(form.dataset.zipIndex, window.location.href);
        const response = await fetch(indexUrl);
        if (!response.ok) throw new Error(`ZIP index request failed: ${response.status}`);

        const rows = (await response.text()).trim().split(/\r?\n/);
        const header = rows.shift();
        if (header !== "zip,lat,lon") throw new Error("Unexpected ZIP index format");

        zipCentroids = new Map(
          rows.flatMap((row) => {
            const [zip, latitude, longitude] = row.split(",");
            const lat = Number(latitude);
            const lon = Number(longitude);
            if (!/^\d{5}$/.test(zip) || !Number.isFinite(lat) || !Number.isFinite(lon)) return [];
            return [[zip, { latitude: lat, longitude: lon }]];
          }),
        );
        return zipCentroids;
      })();

      try {
        return await zipCentroidsRequest;
      } finally {
        zipCentroidsRequest = undefined;
      }
    }

    function cardWithDistance(card, distance) {
      const clone = card.cloneNode(true);
      const heading = clone.querySelector(".upcoming-show__heading");
      if (heading) {
        const distanceElement = document.createElement("p");
        distanceElement.className = "upcoming-show__distance";
        distanceElement.textContent = `${distance.toFixed(1)} miles away`;
        heading.append(distanceElement);
      }
      return clone;
    }

    function showMatches(matches) {
      const fragment = document.createDocumentFragment();
      for (const { card, distance } of matches.sort(
        (first, second) => first.distance - second.distance,
      )) {
        fragment.append(cardWithDistance(card, distance));
      }
      grid.replaceChildren(fragment);
      results.hidden = matches.length === 0;
      return matches.length;
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();

      const zip = input.value.trim();
      const currentSearch = ++searchNumber;
      clearResults();
      clearButton.hidden = false;
      status.textContent = "Looking for nearby shows...";

      let centroids;
      try {
        centroids = await getZipCentroids();
      } catch {
        if (currentSearch !== searchNumber) return;
        status.textContent = "Nearby search is unavailable right now. Please try again.";
        return;
      }
      if (currentSearch !== searchNumber) return;

      const searchLocation = centroids.get(zip);
      if (!searchLocation) {
        status.textContent = `ZIP code ${zip} is not in the local location data.`;
        return;
      }

      const nearbyMatches = locatedShows
        .map((show) => ({
          ...show,
          distance: distanceInMiles(
            searchLocation.latitude,
            searchLocation.longitude,
            show.latitude,
            show.longitude,
          ),
        }))
        .filter((show) => show.distance <= 10);
      const matchCount = showMatches(nearbyMatches);

      const unmappedCount = cards.length - locatedShows.length;
      const matchText = matchCount
        ? `${matchCount} upcoming ${matchCount === 1 ? "show is" : "shows are"} within 10 miles of ${zip}.`
        : `No mapped shows are within 10 miles of ${zip}.`;
      const unmappedText = unmappedCount
        ? ` ${unmappedCount} upcoming ${unmappedCount === 1 ? "dated show has" : "dated shows have"} no verified map location.`
        : "";
      status.textContent = `${matchText}${unmappedText}`;
    });

    clearButton.addEventListener("click", () => {
      searchNumber += 1;
      form.reset();
      clearResults();
      status.textContent = "";
      input.focus();
    });

    nearbySection.hidden = false;
  }
}
