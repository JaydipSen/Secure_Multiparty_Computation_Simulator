import secrets
import pandas as pd
import streamlit as st

# Educational MPC simulator. All parties are simulated in one Python process.
DEFAULT_PRIME = 2**61 - 1

st.set_page_config(page_title="Secure Multiparty Computation Lab", page_icon="🔐", layout="wide")

def is_prime_64(n: int) -> bool:
    """Deterministic Miller-Rabin primality test for integers below 2**64."""
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small_primes:
        if n % p == 0:
            return n == p

    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    # This base set is deterministic for all n < 2**64.
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def split_secret(value: int, n: int, modulus: int):
    """Create n additive shares whose modular sum equals value."""
    shares = [secrets.randbelow(modulus) for _ in range(n - 1)]
    shares.append((value - sum(shares)) % modulus)
    return shares

def reconstruct(shares, modulus):
    return sum(int(x) for x in shares) % modulus

def share_many(values, n, modulus):
    return {name: split_secret(int(value) % modulus, n, modulus)
            for name, value in values.items()}

def beaver_multiply(x_shares, y_shares, modulus):
    """Simulate additive-share multiplication using a Beaver triple."""
    n = len(x_shares)
    a = secrets.randbelow(modulus)
    b = secrets.randbelow(modulus)
    c = (a * b) % modulus
    a_sh = split_secret(a, n, modulus)
    b_sh = split_secret(b, n, modulus)
    c_sh = split_secret(c, n, modulus)

    # Parties open only masked differences d=x-a and e=y-b.
    d = (reconstruct(x_shares, modulus) - a) % modulus
    e = (reconstruct(y_shares, modulus) - b) % modulus
    z_shares = []
    for i in range(n):
        zi = (c_sh[i] + d * b_sh[i] + e * a_sh[i]) % modulus
        if i == 0:
            zi = (zi + d * e) % modulus
        z_shares.append(zi)
    return {
        "a_shares": a_sh, "b_shares": b_sh, "c_shares": c_sh,
        "d": d, "e": e, "z_shares": z_shares,
        "a": a, "b": b, "c": c
    }

st.title("🔐 Secure Multiparty Computation Lab")
st.caption("An interactive, classroom-oriented simulator of additive secret sharing and Beaver-triple multiplication.")
st.warning(
    "Educational demonstration only: this app simulates all parties inside one process. "
    "It is not a production MPC implementation and does not provide network security, "
    "authenticated channels, malicious-party security, or independently isolated participants."
)

with st.sidebar:
    st.header("Experiment settings")
    n = st.slider("Number of parties", min_value=2, max_value=8, value=3)
    # Use a text field: st.number_input is limited by JavaScript's
    # safe-integer range (2**53 - 1), while this demo's default prime is 2**61 - 1.
    prime_text = st.text_input(
        "Prime modulus",
        value=str(DEFAULT_PRIME),
        help="Enter a prime integer below 2^64. The default is the Mersenne prime 2^61−1."
    )
    try:
        prime = int(prime_text.strip())
    except ValueError:
        st.error("Enter a valid whole-number prime modulus.")
        st.stop()

    if prime < 101 or prime >= 2**64 or not is_prime_64(prime):
        st.error("The modulus must be a prime integer between 101 and 2^64−1.")
        st.stop()

    st.caption(f"Arithmetic is performed modulo {prime:,}.")
    st.divider()
    st.markdown("**Quick guide**")
    st.markdown("1. Enter private inputs.\n2. Generate shares.\n3. Compute locally on shares.\n4. Reconstruct only the intended output.")

tab1, tab2, tab3, tab4 = st.tabs([
    "Overview", "Secure sum", "Secure multiplication", "Protocol & security"
])

with tab1:
    st.subheader("What is secure multiparty computation?")
    st.write(
        "Secure multiparty computation (MPC) allows a group of parties to compute a function "
        "over their private inputs while limiting what each party learns about the others' inputs."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Parties supported", "2–8")
    c2.metric("Sharing method", "Additive")
    c3.metric("Arithmetic", "Finite field / modular")
    st.markdown("#### Typical workflow")
    st.markdown("""
    1. **Input:** each party holds a private value.
    2. **Secret sharing:** each value is split into random-looking shares.
    3. **Local computation:** parties operate on their own shares.
    4. **Communication:** protocol messages are exchanged (simulated here).
    5. **Output:** shares are combined to reveal the agreed result.
    """)
    st.info("This lab focuses on additive secret sharing and a Beaver-triple multiplication protocol.")

with tab2:
    st.subheader("Privacy-preserving sum")
    st.write("Each participant contributes one integer. The app secret-shares each input, adds corresponding shares locally, and reconstructs the total.")
    default_values = [12, 25, 37, 18, 9, 14, 21, 5]
    cols = st.columns(min(n, 4))
    values = []
    for i in range(n):
        with cols[i % len(cols)]:
            values.append(int(st.number_input(
                f"Party {i+1} private input", min_value=-10**9, max_value=10**9,
                value=default_values[i], step=1, key=f"sum_input_{i}"
            )))
    if st.button("Generate shares and compute sum", type="primary", key="run_sum"):
        input_shares = [split_secret(v % prime, n, prime) for v in values]
        local_totals = [sum(input_shares[p][j] for p in range(n)) % prime for j in range(n)]
        result = reconstruct(local_totals, prime)
        expected = sum(values) % prime
        st.session_state["sum_run"] = {
            "values": values, "input_shares": input_shares,
            "local_totals": local_totals, "result": result, "expected": expected
        }
    run = st.session_state.get("sum_run")
    if run:
        st.markdown("#### Result")
        a, b, c = st.columns(3)
        a.metric("Reconstructed sum (mod p)", f"{run['result']:,}")
        b.metric("Ordinary integer sum", f"{sum(run['values']):,}")
        c.metric("Verification", "PASS" if run["result"] == run["expected"] else "FAIL")
        st.caption("If the ordinary sum is outside the chosen field range, the modular result is its residue modulo p.")
        rows = []
        for party in range(n):
            row = {"Input owner": f"Party {party+1}"}
            for holder in range(n):
                row[f"Share held by P{holder+1}"] = run["input_shares"][party][holder]
            rows.append(row)
        st.markdown("#### Secret shares (simulator inspection view)")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.markdown("#### Local aggregation")
        st.dataframe(pd.DataFrame({
            "Party": [f"Party {i+1}" for i in range(n)],
            "Locally summed share": run["local_totals"]
        }), use_container_width=True, hide_index=True)
        st.success("The sum of the local aggregate shares reconstructs the total. Individual inputs are not needed for this final reconstruction.")
        csv = pd.DataFrame(rows).to_csv(index=False).encode("utf-8")
        st.download_button("Download share table (CSV)", csv, "mpc_sum_shares.csv", "text/csv")

with tab3:
    st.subheader("Secure multiplication with a Beaver triple")
    st.write("Demonstrates multiplication of two secret-shared values using a correlated random triple (a, b, c), where c = a × b modulo p.")
    left, right = st.columns(2)
    with left:
        x = int(st.number_input("Secret value x", min_value=-10**6, max_value=10**6, value=7, key="mul_x"))
    with right:
        y = int(st.number_input("Secret value y", min_value=-10**6, max_value=10**6, value=9, key="mul_y"))
    if st.button("Run Beaver-triple multiplication", type="primary"):
        xs = split_secret(x % prime, n, prime)
        ys = split_secret(y % prime, n, prime)
        result = beaver_multiply(xs, ys, prime)
        st.session_state["mul_run"] = {"x": x, "y": y, "xs": xs, "ys": ys, **result}
    mrun = st.session_state.get("mul_run")
    if mrun:
        st.markdown("#### Protocol result")
        c1, c2, c3 = st.columns(3)
        c1.metric("x × y (mod p)", f"{reconstruct(mrun['z_shares'], prime):,}")
        c2.metric("Expected residue", f"{(mrun['x']*mrun['y']) % prime:,}")
        c3.metric("Verification", "PASS" if reconstruct(mrun["z_shares"], prime) == (mrun["x"]*mrun["y"]) % prime else "FAIL")
        st.markdown("#### Protocol steps")
        st.markdown(f"""
        1. Generate a random Beaver triple: **a**, **b**, and **c = a × b mod p**.
        2. Secret-share x, y, a, b, and c among {n} parties.
        3. Open the masked differences **d = x − a mod p = {mrun['d']:,}** and **e = y − b mod p = {mrun['e']:,}**.
        4. Each party locally computes its share of **z = c + d·b + e·a + d·e** (the final public term is added by one designated party).
        5. Reconstruct z from the output shares.
        """)
        st.caption("The opened values d and e are masked by fresh random a and b. In a real protocol, the triple must be generated securely, used once, and distributed over authenticated private channels.")
        st.markdown("#### Output shares")
        st.dataframe(pd.DataFrame({
            "Party": [f"Party {i+1}" for i in range(n)],
            "Share of product": mrun["z_shares"]
        }), use_container_width=True, hide_index=True)
        st.markdown("#### Beaver triple (debug view)")
        st.dataframe(pd.DataFrame({
            "Party": [f"Party {i+1}" for i in range(n)],
            "a share": mrun["a_shares"],
            "b share": mrun["b_shares"],
            "c share": mrun["c_shares"]
        }), use_container_width=True, hide_index=True)
        st.warning("The debug view intentionally exposes internal simulator state for teaching. A deployed MPC system must not expose secret shares or Beaver-triple components to an observer.")

with tab4:
    st.subheader("Protocol concepts and security boundaries")
    st.markdown("#### Additive secret sharing")
    st.latex(r"x = (x_1 + x_2 + \cdots + x_n) \bmod p")
    st.write("A value is represented by n shares. Any single share is uniformly random when the other n−1 shares are unknown; all n shares together reconstruct the value.")
    st.markdown("#### Beaver multiplication")
    st.latex(r"d = x-a,\qquad e = y-b")
    st.latex(r"xy = c + d b + e a + de \pmod p")
    st.write("The triple satisfies c = ab. Parties can compute a product on shared values after opening only the masked differences d and e.")
    st.markdown("#### What this demo does and does not guarantee")
    st.dataframe(pd.DataFrame([
        ["Random additive shares", "Demonstrated", "Shares are generated using Python's secrets module."],
        ["Correct modular sum", "Demonstrated", "The aggregate is reconstructed from local aggregate shares."],
        ["Beaver-triple multiplication", "Demonstrated", "A fresh triple is generated for each run."],
        ["Independent networked parties", "Not implemented", "All participants run in one process."],
        ["Authenticated private channels", "Not implemented", "No network transport or identity layer."],
        ["Malicious-adversary security", "Not implemented", "No commitments, proofs, or active consistency checks."],
        ["Production key/triple management", "Not implemented", "No persistence, secure preprocessing service, or lifecycle controls."]
    ], columns=["Property", "Status", "Explanation"]), use_container_width=True, hide_index=True)
    st.info("For real deployments, use a reviewed MPC framework and a protocol selected for the threat model, collusion threshold, network model, and required output policy.")

st.divider()
st.caption("MPC Lab • Educational prototype • Do not use for confidential or production computations.")
