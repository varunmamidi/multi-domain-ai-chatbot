// 1. Get HTML elements

const botList = document.getElementById("bot-list");

const chatMessages =
    document.getElementById("chat-messages");

const chatForm =
    document.getElementById("chat-form");

const messageInput =
    document.getElementById("message-input");

const sendBtn =
    document.getElementById("send-btn");

const newChatBtn =
    document.getElementById("new-chat-btn");

const activeBotName =
    document.getElementById("active-bot-name");

const activeBotDescription =
    document.getElementById("active-bot-description");

const tokenInfo =
    document.getElementById("token-info");

const sidebar =
    document.getElementById("sidebar");

const menuBtn =
    document.getElementById("menu-btn");


// 2. Application state

let bots = [];

let activeBotId = null;

let isLoading = false;

const sessions = {};

const botIcons = {
    restaurant: "🍽️",
    movie: "🎬",
    it_helpdesk: "💻",
    credit_card: "💳",
    course_advisor: "🎓"
};


// 3. Create independent sessions

function createSession() {

    return {
        conversationId: null,
        messages: [],
        totalTokens: 0
    };
}


// 4. Load available chatbots

async function loadBots() {

    try {

        const response = await fetch("/bots");

        if (!response.ok) {
            throw new Error("Unable to load chatbots.");
        }

        bots = await response.json();

        bots.forEach(bot => {

            sessions[bot.id] = createSession();

        });

        if (bots.length === 0) {
            throw new Error("No assistants available.");
        }

        renderBots();

        selectBot(bots[0].id);

    } catch (error) {

        botList.textContent = error.message;

        showError(error.message);

    }

    updateControls();
}


// 5. Display chatbot options

function renderBots() {

    botList.replaceChildren();

    bots.forEach(bot => {

        const button =
            document.createElement("button");

        button.className = "bot-item";

        button.disabled = isLoading;

        if (bot.id === activeBotId) {

            button.classList.add("active");

        }

        const icon =
            document.createElement("span");

        icon.className = "bot-icon";

        icon.textContent =
            botIcons[bot.id] || "🤖";

        const name =
            document.createElement("span");

        name.textContent = bot.name;

        button.append(icon, name);

        button.addEventListener("click", () => {

            selectBot(bot.id);

        });

        botList.appendChild(button);

    });
}


// 6. Select a chatbot

function selectBot(botId) {

    if (isLoading) return;

    const bot = bots.find(
        item => item.id === botId
    );

    if (!bot) return;

    activeBotId = botId;

    activeBotName.textContent = bot.name;

    activeBotDescription.textContent =
        bot.description;

    sidebar.classList.remove("open");

    messageInput.value = "";

    resizeInput();

    renderBots();

    renderMessages();

    updateControls();

    messageInput.focus();
}


// 7. Display welcome screen

function showWelcome() {

    chatMessages.replaceChildren();

    const welcome =
        document.createElement("div");

    welcome.className = "welcome-screen";

    const icon =
        document.createElement("div");

    icon.className = "welcome-icon";

    icon.textContent =
        botIcons[activeBotId] || "AI";

    const heading =
        document.createElement("h1");

    heading.textContent =
        "How can I help you?";

    const description =
        document.createElement("p");

    description.textContent =
        "Start a conversation with your selected assistant.";

    welcome.append(
        icon,
        heading,
        description
    );

    chatMessages.appendChild(welcome);
}


// 8. Create a message bubble

function appendMessage(role, content) {

    const welcome =
        chatMessages.querySelector(".welcome-screen");

    if (welcome) {
        welcome.remove();
    }

    const row =
        document.createElement("div");

    row.className = `message-row ${role}`;

    if (role === "assistant") {

        const avatar =
            document.createElement("div");

        avatar.className = "message-avatar";

        avatar.textContent = "AI";

        row.appendChild(avatar);
    }

    const message =
        document.createElement("div");

    message.className = "message-content";

    message.textContent = content;

    row.appendChild(message);

    chatMessages.appendChild(row);

    scrollToBottom();

    return row;
}


// 9. Render stored messages

function renderMessages() {

    if (!activeBotId) return;

    const session = sessions[activeBotId];

    chatMessages.replaceChildren();

    if (session.messages.length === 0) {

        showWelcome();

    } else {

        session.messages.forEach(message => {

            appendMessage(
                message.role,
                message.content
            );

        });
    }

    tokenInfo.textContent =
        `Tokens: ${session.totalTokens}`;

    scrollToBottom();
}



// 10. Loading indicator


function showTypingIndicator() {

    const row =
        document.createElement("div");

    row.className = "message-row assistant";

    const avatar =
        document.createElement("div");

    avatar.className = "message-avatar";

    avatar.textContent = "AI";

    const indicator =
        document.createElement("div");

    indicator.className = "typing-indicator";

    indicator.setAttribute(
        "aria-label",
        "Assistant is generating a response"
    );

    for (let i = 0; i < 3; i++) {

        indicator.appendChild(
            document.createElement("span")
        );
    }

    row.append(avatar, indicator);

    chatMessages.appendChild(row);

    scrollToBottom();

    return row;
}



// 11. Error display


function showError(message) {

    appendMessage("error", message);
}


// 12. Enable or disable controls


function updateControls() {

    const disabled =
        isLoading || !activeBotId;

    sendBtn.disabled = disabled;

    messageInput.disabled = disabled;

    newChatBtn.disabled = disabled;

    document.querySelectorAll(".bot-item")
        .forEach(button => {

            button.disabled = isLoading;

        });
}



// 13. Send message to FastAPI


async function sendMessage(event) {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message || isLoading || !activeBotId) {
        return;
    }

    const botId = activeBotId;

    const session = sessions[botId];

    isLoading = true;

    updateControls();

    appendMessage("user", message);

    messageInput.value = "";

    resizeInput();

    const typingIndicator =
        showTypingIndicator();

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                bot_id: botId,

                message: message,

                conversation_id:
                    session.conversationId

            })
        });

        const data = await response.json();

        if (!response.ok) {

            if (response.status === 404) {

                session.conversationId = null;
                session.messages = [];
                session.totalTokens = 0;

                throw new Error(
                    "Conversation expired. Please send your message again."
                );
            }

            const detail =
                typeof data.detail === "string"
                    ? data.detail
                    : "Unable to process your message.";

            throw new Error(detail);
        }

        // Store the conversation ID
        // returned by FastAPI.

        session.conversationId =
            data.conversation_id;

        // Store successful user and
        // assistant messages.

        session.messages.push({

            role: "user",

            content: message

        });

        session.messages.push({

            role: "assistant",

            content: data.response

        });

        session.totalTokens +=
            data.total_tokens || 0;

        renderMessages();

    } catch (error) {

        // Restore the last successful history.

        renderMessages();

        showError(
            error.message ||
            "Something went wrong. Please try again."
        );

        // Restore input so the user can retry.

        messageInput.value = message;

        resizeInput();

    } finally {

        typingIndicator.remove();

        isLoading = false;

        updateControls();

        messageInput.focus();
    }
}



// 14. Start a new chat


async function startNewChat() {

    if (!activeBotId || isLoading) return;

    const botId = activeBotId;

    const session = sessions[botId];

    isLoading = true;

    updateControls();

    try {

        if (session.conversationId) {

            const response = await fetch(

                `/conversations/${session.conversationId}`,

                {
                    method: "DELETE"
                }
            );

            if (
                !response.ok &&
                response.status !== 404
            ) {

                throw new Error(
                    "Unable to clear conversation."
                );
            }
        }

        sessions[botId] = createSession();

        messageInput.value = "";

        resizeInput();

        renderMessages();

    } catch (error) {

        showError(error.message);

    } finally {

        isLoading = false;

        updateControls();

        messageInput.focus();
    }
}



// 15. Automatic scrolling


function scrollToBottom() {

    chatMessages.scrollTop =
        chatMessages.scrollHeight;
}



// 16. Resize textarea automatically


function resizeInput() {

    messageInput.style.height = "auto";

    messageInput.style.height =
        Math.min(
            messageInput.scrollHeight,
            160
        ) + "px";
}


// 17. Register event listeners


chatForm.addEventListener(
    "submit",
    sendMessage
);

newChatBtn.addEventListener(
    "click",
    startNewChat
);

messageInput.addEventListener(
    "input",
    resizeInput
);

messageInput.addEventListener(
    "keydown",
    event => {

        if (
            event.key === "Enter" &&
            !event.shiftKey &&
            !event.isComposing
        ) {

            event.preventDefault();

            if (!isLoading) {
                chatForm.requestSubmit();
            }
        }
    }
);

menuBtn.addEventListener(
    "click",
    () => {

        sidebar.classList.toggle("open");

    }
);



// 18. Initialize application


updateControls();

loadBots();