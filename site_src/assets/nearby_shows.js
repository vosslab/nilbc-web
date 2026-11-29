const nearbySection = document.querySelector("[data-nearby-shows]");
const showList = document.querySelector(".show-list");

if (nearbySection && showList) {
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
      cards.forEach((card) => {
        card.querySelector("[data-nearby-shows-distance]")?.remove();
      });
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

    function showDistance(card, distance) {
      const distanceLabel = document.createElement("p");
      distanceLabel.className = "nearby-shows__distance";
      distanceLabel.dataset.nearbyShowsDistance = "";
      distanceLabel.textContent = `${distance.toFixed(1)} miles away`;
      card.append(distanceLabel);
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();

      const zip = input.value.trim();
      const currentSearch = ++searchNumber;
      showAll();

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
      nearbyMatches.forEach((show) => showDistance(show.card, show.distance));
      clearButton.hidden = false;

      const upcomingShows = new Set(eligibleCards.map((card) => card.dataset.showId));
      const locatedShowIds = new Set(locatedShows.map(({ card }) => card.dataset.showId));
      const matchCount = new Set(nearbyMatches.map(({ card }) => card.dataset.showId)).size;
      const unmappedCount = upcomingShows.size - locatedShowIds.size;
      const matchText = matchCount
        ? `${matchCount} upcoming ${matchCount === 1 ? "show is" : "shows are"} within 10 miles of ${zip}.`
        : `No upcoming shows are within 10 miles of ${zip}.`;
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
