type StorageValue = string;

const memoryStore = new Map<string, StorageValue>();

function browserStorageAvailable(): boolean {
  return typeof window !== "undefined" && typeof window.localStorage !== "undefined";
}

export function setItem(key: string, value: StorageValue): void {
  if (browserStorageAvailable()) {
    window.localStorage.setItem(key, value);
    return;
  }

  memoryStore.set(key, value);
}

export function getItem(key: string): StorageValue | null {
  if (browserStorageAvailable()) {
    return window.localStorage.getItem(key);
  }

  return memoryStore.get(key) ?? null;
}

export function removeItem(key: string): void {
  if (browserStorageAvailable()) {
    window.localStorage.removeItem(key);
    return;
  }

  memoryStore.delete(key);
}

export function clearByPrefix(prefix: string): void {
  if (browserStorageAvailable()) {
    const keys: string[] = [];

    for (let index = 0; index < window.localStorage.length; index += 1) {
      const key = window.localStorage.key(index);
      if (key && key.startsWith(prefix)) {
        keys.push(key);
      }
    }

    for (const key of keys) {
      window.localStorage.removeItem(key);
    }

    return;
  }

  for (const key of memoryStore.keys()) {
    if (key.startsWith(prefix)) {
      memoryStore.delete(key);
    }
  }
}
