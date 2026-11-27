(function () {
  "use strict";
  const key = "typebloom-progress-v2";
  const object = value => !!value && typeof value === "object" && !Array.isArray(value);
  function read(fallback = {}) {
    let raw;
    try { raw = localStorage.getItem(key); }
    catch { return fallback; }
    try {
      const value = JSON.parse(raw);
      return object(value) ? value : {};
    } catch { return {}; }
  }
  async function update(transform) {
    const apply = () => {
      const data = transform(read());
      if (!data) return { written: false };
      try {
        localStorage.setItem(key, JSON.stringify(data));
        return { data, written: true };
      } catch {
        return { data, written: false };
      }
    };
    // Serialize lesson, session, goal, and import writes across tabs. The callbacks
    // are synchronous and the lock is held only for one read/modify/write.
    return navigator.locks?.request ? navigator.locks.request(key, apply) : apply();
  }
  window.TypeBloomProgress = { key, read, update };
})();
