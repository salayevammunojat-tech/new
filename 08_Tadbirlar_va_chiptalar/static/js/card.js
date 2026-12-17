const API_URL = "/api/events/";

function cardParts(event) {
  const date = new Date(event.starts_at).toLocaleString("uz-UZ", {
    dateStyle: "short",
    timeStyle: "short",
  });
  const price = event.price ? `${event.price.toLocaleString("uz-UZ")} so'm` : "Bepul";
  return [event.title, `${event.city}, ${date}`, `${price}, bo'sh joy: ${event.free_seats}`];
}

