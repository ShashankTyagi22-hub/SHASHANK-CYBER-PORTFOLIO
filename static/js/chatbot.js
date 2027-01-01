document.addEventListener("DOMContentLoaded", () => {

    const chatbotToggle = document.getElementById("chatbotToggle");
    const chatbotWindow = document.getElementById("chatbotWindow");
    const chatbotClose = document.getElementById("chatbotClose");

    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");

    if (
        !chatbotToggle ||
        !chatbotWindow ||
        !chatbotClose ||
        !chatForm ||
        !chatInput ||
        !chatMessages
    ) {
        return;
    }

    // OPEN CHATBOT
    function openChatbot() {
        chatbotWindow.hidden = false;
        chatbotToggle.setAttribute("aria-expanded", "true");
        chatInput.focus();
    }

    // CLOSE CHATBOT
    function closeChatbot() {
        chatbotWindow.hidden = true;
        chatbotToggle.setAttribute("aria-expanded", "false");
        chatbotToggle.focus();
    }

    chatbotToggle.addEventListener("click", () => {
        if (chatbotWindow.hidden) {
            openChatbot();
        } else {
            closeChatbot();
        }
    });

    chatbotClose.addEventListener("click", closeChatbot);

    // ADD CHAT MESSAGE
    function addMessage(text, sender) {
        const message = document.createElement("div");

        message.className =
            sender === "user" ? "user-message" : "bot-message";

        // textContent prevents HTML injection
        message.textContent = text;

        chatMessages.appendChild(message);

        chatMessages.scrollTop = chatMessages.scrollHeight;

        return message;
    }

    // SEND MESSAGE
    chatForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = chatInput.value.trim();

        if (!message) return;

        addMessage(message, "user");

        chatInput.value = "";
        chatInput.disabled = true;

        const submitButton = chatForm.querySelector(
            'button[type="submit"]'
        );

        submitButton.disabled = true;

        const loadingMessage = addMessage(
            "Thinking...",
            "bot"
        );

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    message: message
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to get a response."
                );
            }

            loadingMessage.textContent =
                result.reply || "Sorry, I couldn't understand that.";

        } catch (error) {
            loadingMessage.textContent =
                "Sorry, the assistant is currently unavailable.";

            console.error("Chatbot error:", error);

        } finally {
            chatInput.disabled = false;
            submitButton.disabled = false;
            chatInput.focus();
        }
    });

});