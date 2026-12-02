import rules from '@/domain/market-boundary/additive-schema-compatibility-v1.json';
import { requireBoundary } from '@/domain/market-boundary/validation';

const known = new Set([...rules.cafef.requiredIdentity, ...rules.cafef.requiredEconomics, ...rules.cafef.knownOptional]);

/** Scope is a provider row. Identity, transport and selected economics still run through the adapter. */
export function qualifyCafefAdditiveRow(row: Record<string, unknown>): void {
  for (const field of [...rules.cafef.requiredIdentity, ...rules.cafef.requiredEconomics]) {
    requireBoundary(Object.hasOwn(row, field), 'MISSING_REQUIRED_RAW_CLOSE_FIELDS');
  }
  qualifyCafefAdditiveFields(row, known);
}

export function qualifyCafefAdditiveFields(row: Record<string, unknown>, assigned:ReadonlySet<string>): void {
  for (const field of Object.keys(row)) {
    if (assigned.has(field)) continue;
    const name = field.normalize('NFKC').toLowerCase().replace(/[^a-z0-9]/g, '');
    requireBoundary(!rules.contractSensitiveNameTokens.some(token => name.includes(token)),
      'CONTRACT_SENSITIVE_ADDITIVE_FIELD');
  }
}
