
from flask import Flask, render_template, request
from deep_translator import MyMemoryTranslator
from langdetect import detect, LangDetectException

app = Flask(__name__)

# Get all supported languages
translator = MyMemoryTranslator(
    source="en-GB",
    target="te-IN"
)

SUPPORTED_LANGUAGES = translator.get_supported_languages(as_dict=True)

LANGUAGE_OPTIONS = sorted(
    [(name.title(), code) for name, code in SUPPORTED_LANGUAGES.items()],
    key=lambda item: item[0]
)


# Detect language and return the correct MyMemory locale code
def detect_language(text):
    detected_code = detect(text)

    for name, code in SUPPORTED_LANGUAGES.items():
        if code.split("-")[0].lower() == detected_code.lower():
            return code

    raise ValueError("Detected language is not supported.")


@app.route("/", methods=["GET", "POST"])
def home():

    translated_text = ""
    original_text = ""
    error = ""

    selected_source = "auto"
    selected_target = "te-IN"

    if request.method == "POST":

        original_text = request.form.get("text", "").strip()
        selected_source = request.form.get("source", "auto")
        selected_target = request.form.get("target", "te-IN")

        try:

            if not original_text:
                error = "Please enter some text."

            elif len(original_text) > 5000:
                error = "Text cannot exceed 5000 characters."

            elif selected_source != "auto" and selected_source == selected_target:
                error = "Please select two different languages."

            else:

                # Detect source language if Auto Detect is selected
                if selected_source == "auto":
                    source_code = detect_language(original_text)
                else:
                    source_code = selected_source

                # Translate text
                translated_text = MyMemoryTranslator(
                    source=source_code,
                    target=selected_target
                ).translate(original_text)

                # Check API response
                if translated_text is None or not str(translated_text).strip():

                    translated_text = ""

                    error = (
                        "The translation service returned an empty result. "
                        "Try entering the text in its original language script "
                        "instead of English-letter pronunciation."
                    )

        except LangDetectException:

            error = (
                "Unable to detect the language. "
                "Please select the source language manually."
            )

        except Exception as e:

            print("Translation Error:", repr(e))

            translated_text = ""

            error = (
                "Translation failed. The translation service may be busy "
                "or may not support this language pair. Please try again."
            )

    return render_template(
        "index.html",
        languages=LANGUAGE_OPTIONS,
        original_text=original_text,
        translated_text=translated_text,
        error=error,
        selected_source=selected_source,
        selected_target=selected_target
    )


if __name__ == "__main__":
    app.run(debug=True)
