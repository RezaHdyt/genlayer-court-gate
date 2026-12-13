// Partner call: Certisyn public verification API (no key, no account).
// 1) Coverage/capability  2) Registry search for the counterparty
// Output is the evidence bundle that feeds CourtGate.create_deal().
const CAPABILITY = "https://certisyn.com/api/v1/verification/capability";
const REGISTRY = "https://certisyn.com/api/v1/registry/search?q=";

export async function partnerCheck(counterparty, domain) {
  const capRes = await fetch(CAPABILITY);
  const capability = await capRes.json();
  const declared = capability.domains.map((d) => ({
    id: d.id,
    title: d.title,
    maturity: d.maturity,
  }));
  const match = declared.find((d) => d.id === domain) || null;

  const regRes = await fetch(REGISTRY + encodeURIComponent(counterparty));
  const registry = await regRes.json();

  return {
    partner: "Certisyn",
    capability_url: CAPABILITY,
    denominators: capability.denominators,
    declared_domains: declared,
    claimed_domain: domain,
    domain_declared: Boolean(match),
    domain_maturity: match?.maturity ?? null,
    registry_query: counterparty,
    registry_total: registry.total,
    registry_hits: (registry.data || []).map((r) => ({
      target: r.target_org_name,
      verdict: r.verdict,
      last_analysis_at: r.last_analysis_at,
    })),
    checked_at: new Date().toISOString(),
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const counterparty = process.argv[2] || "Acme Corporation";
  const domain = process.argv[3] || "orbital";
  console.log(JSON.stringify(await partnerCheck(counterparty, domain), null, 2));
}
