import pandas as pd
import ebird.api

import streamlit as st
import birdnames

# st.set_page_config(layout="wide")
st.title("Get eBird Regional Species List")


@st.cache_data
def load_country_table():
    return pd.read_csv("./data/countries.csv")


@st.cache_data
def load_region1_table():
    return pd.read_csv("./data/subnational1_regions.csv")


@st.cache_data
def load_region2_table():
    return pd.read_csv("./data/subnational2_regions.csv")


to_common = birdnames.Converter(
    from_type="ebird_code",
    to_type="common_name",
    from_authority="ebird",
    to_authority="ebird",
)
to_sci = birdnames.Converter(
    from_type="ebird_code",
    to_type="scientific_name",
    from_authority="ebird",
    to_authority="ebird",
)

region1_table = load_region1_table()
region2_table = load_region2_table()
country_table = load_country_table()


with st.expander("Instructions"):
    st.markdown(
        """
    This app retrieves a list of bird species for a specified region using the eBird API.
    Follow these steps:
    1. Obtain an eBird API key from [eBird API Key Request](https://ebird.org/api/keygen) if you don't have one yet.
        > Though it may seem intimidating, the process is straightforward and often gives a key instantly.
    2. Find your region or country code using the search function.
        > You can copy a country code, subnational1 code, or subnational2 code into the search box below. 
    3. Enter your eBird API key and the region or country code in the respective input fields.
    4. Click "Get Species List" to retrieve the species list for the specified region.
    5. If needed, download the species list as a CSV file.
    """
    )

with st.expander("Find your region or country code"):
    st.text_input(
        "Search for countries or regions (state/province/county/etc)", key="search_term"
    )

    # Display matching regions or countries

    if "search_term" in st.session_state and st.session_state["search_term"]:
        search_term = st.session_state["search_term"].lower()

        matching_countries = country_table[
            country_table["country_name"].str.lower().str.contains(search_term)
            | country_table["country_code"].str.lower().str.contains(search_term)
        ]
        if not matching_countries.empty:
            st.write("Matching Countries")
            st.write(matching_countries)

        matching_region2 = region2_table[
            region2_table["subnational2_name"].str.lower().str.contains(search_term)
            | region2_table["subnational2_code"].str.lower().str.contains(search_term)
        ]
        if not matching_region2.empty:
            st.write("Matching Subnational2 Regions")
            st.write(matching_region2)

        matching_region1 = region1_table[
            region1_table["subnational1_name"].str.lower().str.contains(search_term)
            | region1_table["subnational1_code"].str.lower().str.contains(search_term)
        ]
        if not matching_region1.empty:
            st.write("Matching Subnational1 Regions")
            st.write(matching_region1)

        if (
            matching_countries.empty
            and matching_region1.empty
            and matching_region2.empty
        ):
            st.write("No matching regions or countries found.")

cols = st.columns(2)
with cols[0]:
    st.text_input("eBird API Key", key="ebird_api_key", type="password")
with cols[1]:
    st.text_input("eBird Region or Country Code", key="ebird_region_code")

if st.button("Get Species List"):
    if "ebird_api_key" not in st.session_state or not st.session_state["ebird_api_key"]:
        st.error("Please enter your eBird API key.")
    elif (
        "ebird_region_code" not in st.session_state
        or not st.session_state["ebird_region_code"]
    ):
        st.error("Please enter a region or country code.")
    else:
        try:
            species_list = ebird.api.get_species_list(
                st.session_state["ebird_api_key"], st.session_state["ebird_region_code"]
            )
            if species_list:
                df = pd.DataFrame(species_list, columns=["eBird Species Code"])
                df["Common Name"] = to_common.convert(df["eBird Species Code"].tolist())
                df["Scientific Name"] = to_sci.convert(
                    df["eBird Species Code"].tolist()
                )
                st.write(f"{len(df)} species entries.")
                # download button
                st.download_button(
                    label="Download CSV",
                    data=df.to_csv(index=False),
                    file_name=f"ebird_species_list_{st.session_state['ebird_region_code']}.csv",
                    mime="text/csv",
                )
                st.write(df)
            else:
                st.write("No species found for this region.")
        except Exception as e:
            st.error(f"An error occurred: {e}")

# data ingestion:
# df=pd.read_csv('./data/subnational1_regions.csv')
# df=df[['subnational1_name','subnational1_code','country_name']]
# df.to_csv('./data/subnational1_regions.csv',index=False)
# df=pd.read_csv('./data/subnational2_regions.csv')
# df=df[['subnational2_name','subnational2_code','subnational1_name','country name']]
# df.to_csv('./data/subnational2_regions.csv',index=False)
