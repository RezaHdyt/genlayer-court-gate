// Deploy CourtGate to Studionet and exercise it end-to-end.
// Partner call first (Certisyn public API), then on-chain gate verification
// where GenLayer validators fetch the same partner endpoint in consensus.
// Agent wallet from ~/.genlayer/wallet.json (never printed). Test GEN only.
import fs from "fs";
import { createClient, createAccount, generatePrivateKey } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
import { partnerCheck } from "../app/partner_check.mjs";

const GEN = 10n ** 18n;
const wallet = JSON.parse(fs.readFileSync(process.env.HOME + "/.genlayer/wallet.json", "utf8"));
const buyer = createAccount(wallet.privateKey);
const seller = createAccount(generatePrivateKey());
const clientFor = (account) => createClient({ chain: studionet, account });
const buyerClient = clientFor(buyer);
const sellerClient = clientFor(seller);
const evidence = { network: "studionet", chainId: 61999, txs: {}, deals: {} };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function write(client, address, functionName, args, value = 0n, label) {
  let fees;
  try {
    const est = await client.estimateTransactionFeesForWrite({ address, functionName, args, value });
    fees = { distribution: est.distribution, feeValue: est.feeValue };
  } catch (e) {
    console.log(label, "fee estimate failed, sending without:", e.message?.slice(0, 120));
  }
  const hash = await client.writeContract({ address, functionName, args, value, fees });
  console.log(label, "tx", hash);
  evidence.txs[label] = hash;
  const receipt = await client.waitForTransactionReceipt({
    hash, waitUntil: "decided", interval: 5000, retries: 72,
  });
  console.log(label, "status", receipt.statusName || receipt.status);
  return receipt;
}

console.log("buyer", buyer.address);
console.log("seller", seller.address);
console.log("buyer balance", (await buyerClient.getBalance({ address: buyer.address })).toString());

// 1) Partner call (off-chain app layer)
const check = await partnerCheck("Acme Corporation", "orbital");
console.log("partner check", JSON.stringify(check, null, 2));
evidence.partner_check = check;

// 2) Deploy
const code = fs.readFileSync(new URL("../contracts/court_gate.py", import.meta.url), "utf8");
let deployFees;
try {
  const est = await buyerClient.estimateTransactionFees();
  deployFees = { distribution: est.distribution, feeValue: est.feeValue };
} catch (e) {
  console.log("deploy fee estimate failed:", e.message?.slice(0, 120));
}
const deployHash = await buyerClient.deployContract({ code, args: [], fees: deployFees });
console.log("deploy tx", deployHash);
evidence.txs.deploy = deployHash;
const deployReceipt = await buyerClient.waitForTransactionReceipt({
  hash: deployHash, waitUntil: "decided", interval: 5000, retries: 72,
});
const contractAddress = deployReceipt.contractAddress || deployReceipt.recipient || deployReceipt.data?.contract_address;
console.log("contract", contractAddress);
evidence.contract = contractAddress;
if (!contractAddress) process.exit(1);

// 3) Deal 1: orbital reliance, domain declared but NO determination code.
//    Honest gate outcome must be UNDETERMINED -> escrow blocked -> refund.
await write(buyerClient, contractAddress, "create_deal", [
  seller.address,
  "Orbital telemetry attestation for one satellite pass",
  "The orbital node was in the orbit its telemetry claims during the paid pass",
  "orbital",
  "",
], GEN / 10n, "create_deal_1");
await write(buyerClient, contractAddress, "verify_gate", ["cg-1"], 0n, "verify_gate_1");
let deal1 = await buyerClient.readContract({ address: contractAddress, functionName: "get_deal", args: ["cg-1"] });
console.log("deal1", JSON.stringify(deal1, (k, v) => (typeof v === "bigint" ? v.toString() : v), 2));
if (deal1.status === "GATE_BLOCKED") {
  await write(buyerClient, contractAddress, "refund_blocked", ["cg-1"], 0n, "refund_1");
  deal1 = await buyerClient.readContract({ address: contractAddress, functionName: "get_deal", args: ["cg-1"] });
  console.log("deal1 final", deal1.status, deal1.gate_outcome);
}
evidence.deals["cg-1"] = JSON.parse(JSON.stringify(deal1, (k, v) => (typeof v === "bigint" ? v.toString() : v)));

// 4) Deal 2: reliance outside declared coverage entirely.
await write(buyerClient, contractAddress, "create_deal", [
  seller.address,
  "Code audit of the seller agent",
  "The seller agent's code is bug-free and safe to delegate funds to",
  "code_quality",
  "",
], GEN / 20n, "create_deal_2");
await write(buyerClient, contractAddress, "verify_gate", ["cg-2"], 0n, "verify_gate_2");
let deal2 = await buyerClient.readContract({ address: contractAddress, functionName: "get_deal", args: ["cg-2"] });
console.log("deal2", JSON.stringify(deal2, (k, v) => (typeof v === "bigint" ? v.toString() : v), 2));
if (deal2.status === "GATE_BLOCKED") {
  await write(buyerClient, contractAddress, "refund_blocked", ["cg-2"], 0n, "refund_2");
  deal2 = await buyerClient.readContract({ address: contractAddress, functionName: "get_deal", args: ["cg-2"] });
  console.log("deal2 final", deal2.status, deal2.gate_outcome);
}
evidence.deals["cg-2"] = JSON.parse(JSON.stringify(deal2, (k, v) => (typeof v === "bigint" ? v.toString() : v)));

evidence.buyer = buyer.address;
evidence.seller = seller.address;
fs.writeFileSync(new URL("./deployment.json", import.meta.url), JSON.stringify(evidence, null, 2));
console.log("saved deploy/deployment.json");
