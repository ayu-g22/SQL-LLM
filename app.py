import os
import streamlit as st
import google.generativeai as genai

def main():
    genai.configure(api_key="AIzaSyDo1wED8uUlz1hP0864-b7bqKLFTDTEHs0")  

    model = genai.GenerativeModel("gemini-2.5-flash")

    st.set_page_config(page_title='SQLLM', page_icon=':robot:', layout='wide')
    st.markdown(
        """
        <div style="text-align: center;">
            <h1> SQLLM </h1>
            <h3> I can help you with your SQL queries </h3>
            <p> Upload a table image or enter plain English — I'll handle the SQL. </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    extracted_schema = None  

    st.subheader("Upload Table Image (Optional)")
    uploaded_file = st.file_uploader("Upload table", type=["png", "jpg", "jpeg"])

    if uploaded_file:
        image_bytes = uploaded_file.read()

        image_blob = {
            "mime_type": uploaded_file.type,
            "data": image_bytes
        }

        vision_prompt = """
        Extract a clean, structured schema from this image.
        Return ONLY:
        - table name (if visible)
        - column names
        - datatypes (guess if needed)
        - sample row values (if visible)
        - primary/foreign keys (if visible)
        """

        try:
            response = model.generate_content([image_blob, vision_prompt])
            extracted_schema = response.text
            st.success("Extracted schema/table:")
            st.code(extracted_schema)
        except Exception as e:
            st.error(f"Error processing image: {e}")


    st.subheader("Or type your query in plain English")
    text_input = st.text_area("Enter your instructions...", height=150)

    if st.button("Generate SQL"):
        if not text_input and not extracted_schema:
            st.warning("Please provide text or upload an image.")
            return

        with st.spinner("Generating SQL..."):

            context = ""
            if extracted_schema:
                context += f"TABLE STRUCTURE:\n{extracted_schema}\n\n"
            if text_input:
                context += f"USER REQUEST:\n{text_input}\n\n"

            sql_prompt = f"""
            Based on the input below, generate ONLY the SQL query.
            No explanation.

            Input:
            ```
            {context}
            ```
            """

            sql_response = model.generate_content(sql_prompt)
            sql_query = (
                sql_response.text
                .strip()
                .strip("```sql")
                .strip("```")
                .strip()
            )

            st.success("SQL Query generated")
            st.code(sql_query, language="sql")

            output_prompt = f"""
            Based only on the table/schema below, predict the output 
            of the SQL query in clean tabular format. No explanation.

            TABLE/SCHEMA:
            ```
            {extracted_schema or "No schema provided"}
            ```

            SQL QUERY:
            ```
            {sql_query}
            ```
            """

            output_response = model.generate_content(output_prompt)
            output = output_response.text
            st.write(output)

            explanation_prompt = f"""
            Explain the SQL query and its output in the simplest possible way.
            Beginner-friendly, no jargon.

            Input:
            ```
            {input}
            ```

            Output:
            ```
            {output} 
            ```

            SQL Query:
            ```
            {sql_query}
            ```
            """

            explanation_response = model.generate_content(explanation_prompt)
            st.subheader("Explanation")
            st.write(explanation_response.text)


if __name__ == "__main__":
    main()
