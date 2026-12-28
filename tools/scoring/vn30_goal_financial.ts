// Retained public captures only. No admission, fiscal calendar or unit inference.
import {readFileSync} from 'node:fs';
import {CAFEF_ACTIVE_MODES, payloadHash, type CafeFNamespace} from '../../src/infrastructure/fundamentals/cafef';
import {candidateOnly, normalizeStructuredResponse, type StructuredRawResponse} from '../../src/infrastructure/fundamentals/structured-normalization';

const {ticker, cutoff, sector} = JSON.parse(readFileSync(0, 'utf8'));
if (!/^[A-Z]{3}$/.test(ticker) || ticker === 'ALL') throw Error('INVALID_SYMBOL');
// Same dispatch as hybrid-input, with the goal's qualified sector.
const namespace: CafeFNamespace = sector === 'BANK' || sector === 'SECURITIES' ? sector :
  sector === 'REAL_ESTATE' || ticker === 'VIC' ? 'REAL_ESTATE' :
  sector === 'CONGLOMERATE' ? 'OTHER_SPECIAL' : 'STANDARD_CORPORATE';
const index = readFileSync('data/manual-extracted-api/requests.json');
const rows: StructuredRawResponse[] = JSON.parse(index.toString('utf8'));
const attempts = rows.flatMap<Record<string, unknown>>((request, i) => {
  if (request.symbol !== ticker) return [];
  const reference = {pointer: '/' + i, request};
  if (!CAFEF_ACTIVE_MODES.some(mode => mode === request.TypeTime))
    return [{...reference, result: 'REPLAY_ONLY'}];
  try {
    if (request.httpStatus !== 200 || request.error) throw Error('CAPTURE_FAILED');
    if (!/^data\/manual-extracted-api\/raw\/cafef\/[0-9a-f]{64}\.json$/.test(request.rawPayloadLocation))
      throw Error('INVALID_CAPTURE_LOCATION');
    const bytes = readFileSync(request.rawPayloadLocation);
    if (payloadHash(bytes) !== request.payloadHash) throw Error('CAPTURE_HASH_MISMATCH');
    const normalized = normalizeStructuredResponse(bytes.toString('utf8'), request, namespace);
    const facts = candidateOnly(normalized.facts).filter(f => f.periodEnd <= cutoff);
    return [{...reference, result: facts.length ? 'CANDIDATES' : 'NO_MAPPED_FACTS',
      facts, events: normalized.events}];
  } catch (error) {
    return [{...reference, result: 'UNRESOLVED', reason: String(error)}];
  }
});
process.stdout.write(JSON.stringify({ticker, cutoff, namespace, indexHash: payloadHash(index),
  attempts, productionAdmissible: false}));
