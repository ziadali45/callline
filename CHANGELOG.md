# Changelog

## Unreleased

- Billing desk reports and guarded actions (ageing bands, credit
  utilisation, void/partial-credit/suspension/renewal guards).
- Catalogue now declares 376 reports and 104 actions (922 leaves).

## 0.2.0

- Second-order desk reports and guarded actions for interactions,
  scheduling, quality, campaigns, telephony, workforce, and
  compliance (ageing bands, breach risk,
  overlap and exhaustion guards), with exact-figure scenario tests.
- Catalogue now declares 243 reports and 69 actions (754 leaves).
- Typed boundary errors: status in update values refused, database
  permission and sqlite failures surface as typed environment errors.

## 0.1.0

- Contact centre operations CLI: 72 entities across clients, queues,
  people, scheduling, interactions, quality, campaigns, telephony,
  workforce, compliance, facilities, and finance.
- Declaration-driven records with lifecycles, cross-entity validators,
  audited mutations, and sequence codes.
- 116 declared reports with alert shaping and 36 transactional actions.
- Export/import with reference remapping, verified backup/restore,
  health and Prometheus metrics, structured JSON logging.
