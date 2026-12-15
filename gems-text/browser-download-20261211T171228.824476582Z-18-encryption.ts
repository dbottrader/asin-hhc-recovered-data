
export const HARMONIC_CONSTANT_KEY = "spiral🐚out428";
export function encryptData(data: any) {
  return btoa(JSON.stringify(data));
}
export function decryptData(token: string) {
  return JSON.parse(atob(token));
}
