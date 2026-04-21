"""
Name: Fiza Raju
Data: Starbucks in the USA
"""

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


st.set_page_config(
    page_title="Starbucks USA Explorer",
    page_icon="☕",
    layout="wide"
)


def load_data(file_path="usa_starbucks (1).csv", only_us=True):
    df = pd.read_csv(file_path)

    keep_cols = [
        "Store Name", "Ownership Type", "Street Address", "City",
        "State/Province", "Country", "Postcode", "Longitude", "Latitude"
    ]
    df = df[keep_cols].copy()

    if only_us:
        df = df[df["Country"] == "US"].copy()

    df["City"] = df["City"].fillna("")
    df["City"] = df["City"].apply(lambda x: str(x).strip().title())

    df["State/Province"] = df["State/Province"].fillna("")
    df["State/Province"] = df["State/Province"].apply(lambda x: str(x).strip().upper())

    df["Ownership Type"] = df["Ownership Type"].fillna("Unknown")
    df["Ownership Type"] = df["Ownership Type"].apply(lambda x: str(x).strip().title())

    df = df.dropna(subset=["Latitude", "Longitude"])

    return df


def filter_data(df, state, ownership_types=None, city_search=""):
    filtered = df[df["State/Province"] == state].copy()

    if ownership_types:
        filtered = filtered[filtered["Ownership Type"].isin(ownership_types)].copy()

    if city_search.strip() != "":
        filtered = filtered[
            filtered["City"].str.contains(city_search, case=False, na=False)
        ].copy()

    return filtered


def get_state_summary(df, state):
    state_df = df[df["State/Province"] == state].copy()

    summary = {
        "stores": int(len(state_df)),
        "cities": int(state_df["City"].nunique()),
        "ownership_types": int(state_df["Ownership Type"].nunique())
    }

    return state_df, summary


def get_top_cities(df, top_n=10):
    city_counts = df.groupby("City").size().reset_index(name="Store Count")
    city_counts = city_counts.sort_values("Store Count", ascending=False).head(top_n)
    return city_counts


def get_top_states(df, top_n=10):
    state_counts = df.groupby("State/Province").size().reset_index(name="Store Count")
    state_counts = state_counts.sort_values("Store Count", ascending=False).head(top_n)
    return state_counts


def make_summary_lines(summary_dict):
    # LIST COMPREHENSION
    return [f"- {key.replace('_', ' ').title()}: {value}" for key, value in summary_dict.items()]


def find_extremes(df):
    counts = df.groupby("City").size().reset_index(name="Store Count")

    if counts.empty:
        return None, None

    max_row = counts.loc[counts["Store Count"].idxmax()]
    min_row = counts.loc[counts["Store Count"].idxmin()]

    return max_row, min_row


def main():
    st.title("☕ Starbucks in the USA Explorer")
    st.sidebar.image("starbucks.jpeg", width=150)

    st.write("Explore Starbucks locations using filters, charts, and a map.")

    df = load_data()

    # DICTIONARY
    state_counts_dict = {}
    for state_name, count in df["State/Province"].value_counts().items():
        state_counts_dict[state_name] = int(count)

    top_state = max(state_counts_dict, key=state_counts_dict.get)

    st.sidebar.header("Filters")

    state_options = sorted(df["State/Province"].dropna().unique())
    selected_state = st.sidebar.selectbox("Choose a state", state_options)

    state_df, summary = get_state_summary(df, selected_state)

    ownership_options = sorted(state_df["Ownership Type"].dropna().unique())

    selected_ownership = st.sidebar.multiselect(
        "Ownership type",
        ownership_options,
        default=ownership_options
    )

    top_n = st.sidebar.slider("Top results", 3, 20, 10)

    city_search = st.sidebar.text_input("Search city")

    filtered_df = filter_data(state_df, selected_state, selected_ownership, city_search)

    summary_lines = make_summary_lines(summary)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("State", selected_state)
    col2.metric("Stores", summary["stores"])
    col3.metric("Cities", summary["cities"])
    col4.metric("Top State", top_state)

    with st.expander("Summary"):
        st.markdown("\n".join(summary_lines))

    st.subheader("Top States")
    top_states = get_top_states(df, top_n)

    fig0, ax0 = plt.subplots()
    ax0.bar(top_states["State/Province"], top_states["Store Count"])
    plt.xticks(rotation=45)
    st.pyplot(fig0)

    if filtered_df.empty:
        st.warning("No data")
        return

    st.subheader("Store Table")
    st.dataframe(filtered_df)

    st.subheader("Top Cities")
    top_cities = get_top_cities(filtered_df, top_n)

    fig1, ax1 = plt.subplots()
    ax1.bar(top_cities["City"], top_cities["Store Count"])
    plt.xticks(rotation=45)
    st.pyplot(fig1)

    st.subheader("Ownership Breakdown")
    ownership_counts = filtered_df["Ownership Type"].value_counts()

    fig2, ax2 = plt.subplots()
    ax2.pie(ownership_counts.values, labels=ownership_counts.index, autopct="%1.1f%%")
    st.pyplot(fig2)

    st.subheader("Map")

    map_data = filtered_df.rename(columns={"Latitude": "lat", "Longitude": "lon"})
    st.map(map_data[["lat", "lon"]])

    st.subheader("Insights")

    max_row, min_row = find_extremes(filtered_df)
    if max_row is not None:
        st.write(f"Most stores: {max_row['City']}")
        st.write(f"Fewest stores: {min_row['City']}")


if __name__ == "__main__":
    main()