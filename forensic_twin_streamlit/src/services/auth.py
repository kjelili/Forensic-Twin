import streamlit as st

def require_password():
    # Optional simple gate; for Streamlit Cloud set APP_PASSWORD in secrets.
    pw = st.secrets.get("APP_PASSWORD", "").strip()
    if not pw:
        return  # no password configured

    if st.session_state.get("authed"):
        return

    with st.sidebar:
        st.markdown("### Sign in")
        entered = st.text_input("Password", type="password")
        if st.button("Unlock") and entered == pw:
            st.session_state["authed"] = True
            st.success("Unlocked")
            st.rerun()

    st.stop()
