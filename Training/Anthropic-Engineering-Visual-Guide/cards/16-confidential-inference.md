# 16. Confidential inference with trusted virtual machines

> **Source:** [Confidential Inference via Trusted Virtual Machines](https://www.anthropic.com/research/confidential-inference-trusted-vms), Anthropic Engineering, June 18, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** keep prompts and model weights encrypted everywhere except inside a small, attested piece of code that is the only thing allowed to decrypt them.

**Where it fits:** Module 9, in the data residency and security section, for the question "who can see our prompts?". Anthropic presents this as research, not a product you can switch on. New to the course.

## The picture

```mermaid
flowchart LR
    subgraph IS["Inference server: mostly untrusted"]
        L["Trusted loader<br/>small, signed, attested"]
        ACC["Accelerator"]
        L <-->|"decrypt, run, re-encrypt"| ACC
    end
    C["Customer prompt<br/>encrypted"] --> API["API server<br/>prompt to tokens"]
    API -->|"encrypted"| IS
    TPM["TPM measures each boot stage"] --> KS["Key server<br/>checks the proof"]
    KS -->|"keys only to a verified loader"| L
    CI["Secure CI<br/>multi-engineer review, signs programs"] -->|"only signed programs run"| L
    IS -->|"encrypted result"| R["Response"]
    classDef trust fill:#dcfce7,stroke:#15803d,color:#111;
    class L,KS,CI trust;
```

## How it works

1. **Two things to protect:** customer data and model weights. Both stay encrypted except at the moment they are used.
2. **Shrink the trusted part.** Most of the inference server can change often and stays untrusted. Only a small loader decrypts inputs, sends work to the accelerator and encrypts the output.
3. **Signed code only.** The loader runs only programs signed by a CI system that needs review by several engineers.
4. **Attestation.** A TPM measures each boot step; the key server releases keys only to machines whose measurements match.
5. **Honest limits.** Encrypted memory shared with accelerators is not mature yet, so for now the design still relies on the cloud provider for physical and hypervisor security.

## Numbers worth quoting

The article gives no performance figures. It is a design write-up.

## The architect's takeaway

This is the trusted computing base idea applied to AI: make the part that can see secrets as small and as reviewed as possible, and prove what is running before you hand it keys. Use it to frame questions to any AI vendor about where plaintext exists.

## Teach it in 10 minutes

1. Ask: "List every place your prompt is readable in plain text on its way through an AI service." Write the answers down.
2. Draw the diagram and show how the design shrinks that list to one small component.
3. Ask what a client in banking or government would still want in the contract, given the "honest limits" point.

## Check yourself

<details>
<summary>1. What does attestation prove, and to whom?</summary>

It proves to the key server that the machine booted the expected software, measured by the TPM, before the server hands over decryption keys.
</details>

<details>
<summary>2. Why keep most of the inference server untrusted?</summary>

So it can change quickly without a full security review. Only the small loader needs the strict signing and attestation, which keeps the trusted part small.
</details>
