export function formatMonth(iso: string | null, month: "short" | "long" = "short") {
  if (!iso) return "";
  return new Intl.DateTimeFormat("en-US", {
    month,
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(iso));
}
