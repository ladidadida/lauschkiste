// The box under another address than the one this page came from (after it has changed networks).

const TIMEOUT_MS = 3000;

const url = (host, path) => `${window.location.protocol}//${host}${window.location.port ? `:${window.location.port}` : ''}${path}`;

const addressOf = (host) => url(host, '');

const pageHost = () => window.location.hostname;

// Whether this browser reaches the box there; the answer itself may not be read from another address
const reachable = async (host) => {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    await fetch(url(host, '/favicon.ico'), { mode: 'no-cors', cache: 'no-store', signal: controller.signal });
    return true;
  }
  catch {
    return false;
  }
  finally {
    clearTimeout(timeout);
  }
};

// Open the page that is shown now from there
const continueAt = (host) => {
  const { pathname, search, hash } = window.location;
  window.location.assign(url(host, pathname + search + hash));
};

export { addressOf, continueAt, pageHost, reachable };
