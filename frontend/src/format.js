export function money(value) { return Number(value ?? 0).toLocaleString('ru-RU', { style:'currency', currency:'RUB', maximumFractionDigits:2 }) }
export function dateTime(value) { return new Date(value).toLocaleString('ru-RU', {dateStyle:'medium',timeStyle:'short'}) }
