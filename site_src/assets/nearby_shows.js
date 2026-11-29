const nearbySection = document.querySelector("[data-nearby-shows]");
const showList = document.querySelector(".show-list");
const results = nearbySection?.querySelector("[data-nearby-shows-results]");

if (nearbySection && showList && results) {
  const cards = [...showList.querySelectorAll(".show-card")];
  const eligibleCards = cards.filter((card) => card.hasAttribute("data-zip-eligible"));

  if (eligibleCards.length) {
    const months = showList.querySelectorAll(".visit-month");
    const markedDays = showList.querySelectorAll(".show-calendar__day--show");
    const form = nearbySection.querySelector("[data-nearby-shows-form]");
    const input = form.querySelector("#nearby-zip");
    const clearButton = nearbySection.querySelector("[data-nearby-shows-clear]");
    const status = nearbySection.querySelector("[data-nearby-shows-status]");
    let zipCentroids;
    let searchNumber = 0;

    function updateVisibility(visibleCards) {
      const visibleShows = new Set([...visibleCards].map((card) => card.dataset.showId));
      cards.forEach((card) => {
        card.hidden = !visibleCards.has(card);
      });
      months.forEach((month) => {
        month.hidden = !month.querySelector(".show-card:not([hidden])");
      });
      markedDays.forEach((day) => {
        const showLabels = day.querySelectorAll("[data-calendar-show]");
        showLabels.forEach((label) => {
          label.hidden = !visibleShows.has(label.dataset.calendarShow);
        });
        day.classList.toggle(
          "show-calendar__day--show",
          day.querySelector("[data-calendar-show]:not([hidden])") !== null,
        );
      });
    }

    function showAll() {
      updateVisibility(new Set(cards));
      results.hidden = true;
      results.replaceChildren();
      clearButton.hidden = true;
    }

    function mappedShows() {
      return eligibleCards.flatMap((card) => {
        const latitude = Number(card.dataset.showLat);
        const longitude = Number(card.dataset.showLon);
        if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) return [];
        return [{ card, latitude, longitude }];
      });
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
    }

    function showMatches(matches) {
      const seen = new Set();
      for (const { card, distance } of matches.sort(
        (first, second) => first.distance - second.distance,
      )) {
        const id = card.dataset.showId;
        if (seen.has(id)) continue;
        seen.add(id);

        const item = document.createElement("li");
        const link = card.querySelector("h4 a").cloneNode(true);
        const date = card.querySelector(".show-card__when").cloneNode(true);
        const location = card.querySelector(".show-card__location")?.textContent;
        const accessNote = card.querySelector(".show-card__access strong")?.cloneNode(true);
        const details = document.createElement("span");
        details.className = "nearby-shows__result-details";
        if (location) details.append(`${location} · `);
        details.append(date, ` · ${distance.toFixed(1)} miles away`);
        item.append(link, details);
        if (accessNote) item.append(accessNote);
        results.append(item);
      }
      results.hidden = seen.size === 0;
      return seen.size;
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();

      const zip = input.value.trim();
      const currentSearch = ++searchNumber;
      showAll();
      status.textContent = "";

      let centroids;
      try {
        centroids = await getZipCentroids();
      } catch {
        if (currentSearch !== searchNumber) return;
        status.textContent = "Nearby search is unavailable right now. Showing all upcoming shows.";
        return;
      }
      if (currentSearch !== searchNumber) return;

      const searchLocation = centroids.get(zip);
      if (!searchLocation) {
        status.textContent = `ZIP code ${zip} is not in the local location data. Showing all upcoming shows.`;
        return;
      }

      const locatedShows = mappedShows();
      const matches = locatedShows.map((show) => ({
        ...show,
        distance: distanceInMiles(
          searchLocation.latitude,
          searchLocation.longitude,
          show.latitude,
          show.longitude,
        ),
      }));
      const nearbyMatches = matches.filter((show) => show.distance <= 10);
      const nearbyCards = new Set(nearbyMatches.map((show) => show.card));

      updateVisibility(nearbyCards);
      const matchCount = showMatches(nearbyMatches);
      clearButton.hidden = false;

      const upcomingShows = new Set(eligibleCards.map((card) => card.dataset.showId));
      const locatedShowIds = new Set(locatedShows.map(({ card }) => card.dataset.showId));
      const unmappedCount = upcomingShows.size - locatedShowIds.size;
      const matchText = matchCount
        ? `${matchCount} upcoming ${matchCount === 1 ? "show is" : "shows are"} within 10 miles of ${zip}.`
        : `No mapped shows are within 10 miles of ${zip}.`;
      const unmappedText = unmappedCount
        ? ` ${unmappedCount} upcoming ${unmappedCount === 1 ? "show has" : "shows have"} no mapped location.`
        : "";
      status.textContent = `${matchText}${unmappedText}`;
    });

    clearButton.addEventListener("click", () => {
      searchNumber += 1;
      form.reset();
      showAll();
      status.textContent = "Showing all upcoming shows.";
      input.focus();
    });

    nearbySection.hidden = false;
  }
}
