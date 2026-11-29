import { Readable } from 'node:stream';
import { getStore } from '@netlify/blobs';
import deck from '../../remote/deck.json' with { type: 'json' };
import outreach from '../../remote/outreach.json' with { type: 'json' };

process.env.MONG_RECORDER_MODE = 'netlify';
const { configureCloud, handleRequest } = await import('../../remote/server.mjs');
configureCloud({ deck, outreach, store: () => getStore({ name: 'monglink-recorder', consistency: 'strong' }) });

export default async function recorder(request, context) {
  const incoming = Object.assign(request.body ? Readable.fromWeb(request.body) : Readable.from([]), {
    url: request.url, method: request.method, headers: Object.fromEntries(request.headers), clientAddress: context.ip,
  });
  let status = 500;
  let headers;
  let payload;
  let headersSent = false;
  await handleRequest(incoming, {
    get headersSent() { return headersSent; },
    writeHead(code, next) { status = code; headers = next; headersSent = true; },
    end(body) { payload = body; },
  });
  return new Response(payload, { status, headers });
}
