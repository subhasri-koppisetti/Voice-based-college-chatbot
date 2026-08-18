let recognition;

let isListening = false;


// ========================================
// CHECK BROWSER SUPPORT
// ========================================

if ("webkitSpeechRecognition" in window) {

    recognition = new webkitSpeechRecognition();

}
else if ("SpeechRecognition" in window) {

    recognition = new SpeechRecognition();

}
else {

    alert(
        "Speech recognition is not supported in this browser."
    );

}


// ========================================
// SPEECH RECOGNITION SETTINGS
// ========================================

if (recognition) {

    recognition.continuous = false;

    recognition.interimResults = false;

    recognition.lang = "en-IN";


    recognition.onstart = function () {

        isListening = true;

        document
            .getElementById("mic-button")
            .classList.add("listening");

        document
            .getElementById("voice-status")
            .innerText =
            "Listening... Speak now 🎤";

    };


    recognition.onresult = function(event) {

        const transcript =
            event.results[0][0].transcript;

        document
            .getElementById("question")
            .value = transcript;

        document
            .getElementById("voice-status")
            .innerText =
            "Question received: " + transcript;

        sendQuestion();

    };


    recognition.onerror = function(event) {

        console.log(event.error);

        document
            .getElementById("voice-status")
            .innerText =
            "Could not understand. Please try again.";

        stopListening();

    };


    recognition.onend = function() {

        stopListening();

    };

}


// ========================================
// START LISTENING
// ========================================

function startListening() {

    if (!recognition) {

        alert(
            "Speech recognition is not supported."
        );

        return;

    }

    if (!isListening) {

        recognition.start();

    }

}


// ========================================
// STOP LISTENING
// ========================================

function stopListening() {

    isListening = false;

    document
        .getElementById("mic-button")
        .classList.remove("listening");

}


// ========================================
// SEND QUESTION
// ========================================

async function sendQuestion() {

    const input =
        document.getElementById("question");

    const question =
        input.value.trim();


    if (question === "") {

        return;

    }


    addUserMessage(question);

    input.value = "";


    try {

        const response = await fetch(
            "/ask",
            {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    question: question
                })

            }
        );


        const data = await response.json();


        addBotMessage(data.answer);

        speak(data.answer);


    }
    catch (error) {

        console.error(error);

        const errorMessage =
            "Sorry, something went wrong. Please try again.";

        addBotMessage(errorMessage);

        speak(errorMessage);

    }

}


// ========================================
// ADD USER MESSAGE
// ========================================

function addUserMessage(message) {

    const chatBox =
        document.getElementById("chat-box");


    const div =
        document.createElement("div");

    div.className = "user-message";


    const messageDiv =
        document.createElement("div");

    messageDiv.innerText = message;


    div.appendChild(messageDiv);

    chatBox.appendChild(div);


    chatBox.scrollTop =
        chatBox.scrollHeight;

}


// ========================================
// ADD BOT MESSAGE
// ========================================

function addBotMessage(message) {

    const chatBox =
        document.getElementById("chat-box");


    const div =
        document.createElement("div");

    div.className = "bot-message";


    const icon =
        document.createElement("div");

    icon.className = "message-icon";

    icon.innerText = "🤖";


    const text =
        document.createElement("div");

    text.innerText = message;


    div.appendChild(icon);

    div.appendChild(text);


    chatBox.appendChild(div);


    chatBox.scrollTop =
        chatBox.scrollHeight;

}


// ========================================
// TEXT TO SPEECH
// ========================================

function speak(text) {

    if (!("speechSynthesis" in window)) {

        return;

    }


    window.speechSynthesis.cancel();


    const speech =
        new SpeechSynthesisUtterance(text);


    speech.lang = "en-IN";

    speech.rate = 0.95;

    speech.pitch = 1;


    window.speechSynthesis.speak(speech);

}


// ========================================
// ENTER KEY
// ========================================

document
    .getElementById("question")
    .addEventListener(
        "keydown",
        function(event) {

            if (event.key === "Enter") {

                sendQuestion();

            }

        }
    );