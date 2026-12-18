
import streamlit as st
import json
import os
from urllib.parse import urlparse

from agents.test_generator import generate_test_cases
from agents.test_executor import execute_test_cases
from agents.failure_analyzer import analyze_failure
from agents.bug_detector import detect_bugs
from agents.report_agent import generate_report
from agents.self_improver import improve_test_cases


# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI API Testing Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI API Testing & Automation Agent")
st.caption("Intelligent API Testing Powered by Groq LLM")

st.divider()


# API CONFIGURATION
st.subheader("API Configuration")

method = st.selectbox(
    "Select HTTP Method",
    ["GET", "POST", "PUT", "DELETE"]
)

if method == "GET":
    default_url = "https://jsonplaceholder.typicode.com/posts/1"
    default_description = "Retrieve a post using its ID"

elif method == "POST":
    default_url = "https://jsonplaceholder.typicode.com/posts"
    default_description = "Create a new post"

elif method == "PUT":
    default_url = "https://jsonplaceholder.typicode.com/posts/1"
    default_description = "Update an existing post"

else:
    default_url = "https://jsonplaceholder.typicode.com/posts/1"
    default_description = "Delete an existing post"


endpoint = st.text_input(
    "API Endpoint",
    value=default_url
)

description = st.text_area(
    "API Description",
    value=default_description
)


# REQUEST BODY
body_text = ""

if method in ["POST", "PUT"]:

    st.subheader("JSON Request Body")

    body_text = st.text_area(
        "Enter JSON data",
        value='''{
    "title": "My Test Post",
    "body": "Testing API using Python",
    "userId": 1
}''',
        height=150
    )


# PERMISSION AND DELETE CONFIRMATION
authorized = st.checkbox(
    "I own this API or have permission to test it."
)

delete_confirmed = True

if method == "DELETE":

    st.warning("DELETE requests perform a deletion operation.")

    delete_confirmed = st.checkbox(
        "I confirm that I want to execute DELETE test requests."
    )


# MAIN TESTING WORKFLOW
if st.button("Generate & Execute Tests", type="primary"):

    parsed_url = urlparse(endpoint)

    if not authorized:

        st.error("Please confirm API testing permission.")

    elif (
        parsed_url.scheme != "https"
        or parsed_url.hostname != "jsonplaceholder.typicode.com"
        or parsed_url.port not in (None, 443)
        or parsed_url.username is not None
        or parsed_url.password is not None
    ):

        st.error(
            "This demo supports only the approved "
            "JSONPlaceholder HTTPS API."
        )

    elif method == "DELETE" and not delete_confirmed:

        st.error("Please confirm DELETE execution.")

    else:

        try:

            # VALIDATE JSON BODY
            custom_body = None

            if method in ["POST", "PUT"]:

                try:

                    custom_body = json.loads(body_text)

                    if not isinstance(custom_body, dict):

                        st.error("Request body must be a JSON object.")
                        st.stop()

                except json.JSONDecodeError:

                    st.error("Invalid JSON. Please correct your request body.")
                    st.stop()


            # STEP 1: GENERATE INITIAL TEST CASES
            st.subheader("1. AI Test Case Generation")

            with st.spinner("LLM is generating test cases..."):

                test_data = generate_test_cases(
                    method,
                    endpoint,
                    description
                )

            if (
                not isinstance(test_data, dict)
                or not isinstance(test_data.get("test_cases"), list)
                or not test_data["test_cases"]
            ):

                st.error("Could not generate valid test cases.")
                st.stop()


            for test in test_data["test_cases"]:

                test["method"] = method
                test["endpoint"] = endpoint

                if method in ["GET", "DELETE"]:
                    test["body"] = None


            # APPLY USER BODY TO POSITIVE TEST
            if method in ["POST", "PUT"]:

                positive_tests = [
                    test for test in test_data["test_cases"]
                    if test.get("category", "").lower() == "positive"
                ]

                if positive_tests:
                    positive_tests[0]["body"] = custom_body
                else:
                    test_data["test_cases"][0]["body"] = custom_body


            st.success("Initial test cases generated successfully!")

            with st.expander("View Initial Test Cases"):
                st.json(test_data)


            # STEP 2: EXECUTE INITIAL TESTS
            st.subheader("2. API Test Execution")

            with st.spinner("Executing initial API tests..."):

                results = execute_test_cases(test_data)

            if not results:

                st.warning("No initial test results were returned.")
                st.stop()


            st.dataframe(results, use_container_width=True)


            # STEP 3: SELF-IMPROVING AI AGENT
            st.subheader("3. Self-Improving AI Testing Agent")

            st.write(
                "The LLM analyzes previous test results "
                "and generates additional test scenarios."
            )

            with st.spinner("AI is learning from test results..."):

                improved_data = improve_test_cases(
                    results,
                    test_data["test_cases"],
                    method,
                    endpoint,
                    description
                )

            improved_cases = improved_data.get("test_cases", [])

            improved_results = []

            if improved_cases:

                st.success(
                    f"AI generated {len(improved_cases)} additional test cases!"
                )

                with st.expander("View AI Improved Test Cases", expanded=True):
                    st.json(improved_data)

                with st.spinner("Executing improved test cases..."):

                    improved_results = execute_test_cases(improved_data)

                if improved_results:

                    st.write("### Improved Test Execution Results")

                    st.dataframe(
                        improved_results,
                        use_container_width=True
                    )

                else:

                    st.warning("Improved tests did not return results.")

            else:

                st.warning(
                    "The AI could not generate additional valid test cases."
                )


            # COMBINE ALL TEST RESULTS
            all_results = results + improved_results


            # FINAL TEST SUMMARY
            st.subheader("4. Overall Testing Summary")

            total = len(all_results)

            passed = sum(
                1 for result in all_results
                if result.get("result") == "PASS"
            )

            failed = sum(
                1 for result in all_results
                if result.get("result") == "FAIL"
            )

            errors = sum(
                1 for result in all_results
                if result.get("result") == "ERROR"
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Tests", total)
            col2.metric("Passed", passed)
            col3.metric("Failed", failed)
            col4.metric("Errors", errors)


            # STEP 5: AI FAILURE ANALYSIS
            st.subheader("5. AI Failure Analysis")

            problem_results = [
                result for result in all_results
                if result.get("result") in ["FAIL", "ERROR"]
            ]

            if problem_results:

                for result in problem_results:

                    with st.expander(
                        result.get("test_name", "Failed Test")
                    ):

                        with st.spinner("LLM is analyzing the failure..."):

                            analysis = analyze_failure(result)

                        st.write(analysis)

            else:

                st.success("No failed or errored tests to analyze.")


            # STEP 6: AI BUG DETECTION
            st.subheader("6. LLM Intelligent Bug Detection")

            with st.spinner("AI is analyzing all API results..."):

                bug_report = detect_bugs(all_results)

            st.markdown(bug_report)


            # STEP 7: PDF REPORT
            st.subheader("7. AI API Testing Report")

            try:

                generate_report(all_results)

                report_path = "reports/API_Test_Report.pdf"

                if os.path.exists(report_path):

                    with open(report_path, "rb") as pdf_file:

                        st.download_button(
                            label="Download API Testing PDF Report",
                            data=pdf_file.read(),
                            file_name="API_Test_Report.pdf",
                            mime="application/pdf"
                        )

                else:

                    st.warning("PDF report file was not created.")

            except Exception as report_error:

                st.error(
                    f"PDF report generation failed: {report_error}"
                )


            st.success(
                "Complete AI API testing and self-improvement workflow finished!"
            )


        except Exception as error:

            st.error(f"An error occurred: {error}")


# FOOTER
st.divider()

st.caption(
    "AI API Testing Agent | Python | Groq LLM | "
    "Streamlit | API Automation | Self-Improving AI"
)

