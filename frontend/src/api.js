async function request(path, options) {
  const response = await fetch(path, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Request failed");
  }
  return data;
}

export const api = {
  rooms: () => request("/api/rooms/"),
  room: (slug) => request(`/api/rooms/${slug}/`),
  reviews: () => request("/api/reviews/"),
  faqs: () => request("/api/faqs/"),
  extras: () => request("/api/extras/"),
  book: (payload) =>
    request("/api/bookings/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  contact: (payload) =>
    request("/api/contact/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
};

export function formatAmd(value) {
  return `AMD ${Number(value || 0).toLocaleString("en-US")}`;
}
