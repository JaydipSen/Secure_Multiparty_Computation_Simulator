# Secure Multiparty Computation (MPC) Lab

An interactive Streamlit teaching application that demonstrates **additive secret sharing**, **privacy-preserving summation**, and **Beaver-triple multiplication**.

## Features

- Configure 2–8 simulated parties.
- Change the prime modulus used for modular arithmetic.
- Split private values into random additive shares.
- Compute a sum by locally aggregating shares and reconstructing the final result.
- Multiply two secret-shared values with a Beaver triple.
- Inspect protocol stages, share tables, opened masked differences, and output shares.
- Review the security properties and limitations of the simulator.
- Download the secure-sum share table as CSV.

## Project files

```text
secure_mpc_streamlit_demo/
├── app.py
├── requirements.txt
└── README.md
```

## Run locally

Python 3.9 or later is recommended.

```bash
# 1. Create and activate a virtual environment (optional but recommended)
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the application
streamlit run app.py
```

Streamlit will display a local URL, typically `http://localhost:8501`.

## How to use

### 1. Overview
Read the introduction and the high-level MPC workflow.

### 2. Secure sum
1. Select the number of parties in the sidebar.
2. Enter one private integer input for each party.
3. Select **Generate shares and compute sum**.
4. Inspect the generated share matrix and each party's local aggregate share.
5. Verify that reconstruction gives the sum modulo the selected prime.
6. Optionally download the share table as CSV.

### 3. Secure multiplication
1. Enter the two values to be multiplied.
2. Select **Run Beaver-triple multiplication**.
3. Inspect the masked differences `d = x − a` and `e = y − b`.
4. Review each party's output share and reconstruct the product modulo the prime.

### 4. Protocol & security
Review the mathematical descriptions and the table distinguishing implemented features from security properties that are outside this demo's scope.

## Mathematical notes

### Additive sharing

For a value `v` and `n` parties, the program samples `n−1` random values modulo `p` and chooses the final share so that:

`v = (s1 + s2 + ... + sn) mod p`

### Secure sum

Each party's input is shared among all simulated parties. Each holder adds the shares it holds locally. The local totals are then added modulo `p` to reconstruct the sum.

### Beaver multiplication

The simulator creates random `a` and `b`, computes `c = ab mod p`, and shares all three values. For shared inputs `x` and `y`, it opens the masked differences `d = x−a` and `e = y−b`. The output shares represent:

`xy = c + d*b + e*a + d*e (mod p)`

The public `d*e` term is assigned to one designated share to avoid adding it `n` times.

## Important security disclaimer

**This is an educational simulator, not a secure production MPC system.**

- All parties and all shares exist in one Python process and are visible to the application operator.
- The app does not implement independent party machines, network protocols, authenticated channels, transport encryption, access control, malicious-party defenses, or secure preprocessing.
- The share and Beaver-triple debug tables intentionally reveal internal values for learning.
- The application does not establish a formal privacy guarantee for an operational deployment.
- A real protocol must define its adversary model, collusion threshold, output policy, communication security, randomness, preprocessing, and lifecycle management.
- Beaver triples must be generated securely and **never reused**. This demo generates a fresh triple for each multiplication run.

Use reviewed cryptographic libraries and expert security review before any real-world deployment. Do not enter confidential or sensitive data.

## Suggested classroom exercises

1. Change the number of parties while keeping the input values fixed. Observe how the share table changes while the reconstructed sum remains constant.
2. Run the same experiment several times. Notice that shares change because they are randomized.
3. Change the modulus and compare the ordinary sum with its modular residue.
4. Execute Beaver multiplication repeatedly and compare the fresh triples and masked differences.
5. Explain why revealing every share defeats the privacy objective, even though the protocol's arithmetic is correct.

## Potential extensions

- Separate party clients communicating over authenticated channels.
- Threshold reconstruction and configurable collusion models.
- Secure comparison and greater-than protocols.
- Private set intersection.
- Secret-shared machine-learning statistics.
- Auditable message transcripts and protocol timing.
- Integration with a reviewed MPC framework.

## License

Choose and add a license appropriate for your repository (for example, MIT) before publishing.
