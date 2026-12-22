
const $ = (selector) => document.querySelector(selector);

const $$ = (selector) => document.querySelectorAll(selector);

let registeredTools = [];
let isProcessing = false;

const validPages = [
    "overview",
    "studio",
    "sources",
    "tools",
    "activity"
];

// ================= API HELPER =================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {

        const detail = typeof data.detail === "string"
            ? data.detail
            : "Request failed. Please try again.";

        throw new Error(detail);
    }

    return data;
}

// ================= ELEMENT HELPER =================

function createElement(tag, className, text) {

    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}

function formatContent(content) {

    if (typeof content === "string") {
        return content;
    }

    if (Array.isArray(content)) {

        return content.map(item => {

            if (typeof item === "string") {
                return item;
            }

            return item.text || JSON.stringify(item, null, 2);

        }).join("\n");
    }

    return JSON.stringify(content, null, 2) || "";
}

// ================= NAVIGATION =================

function showPage(pageName) {

    if (!validPages.includes(pageName)) {
        pageName = "overview";
    }

    $$(".page").forEach(page => {

        page.classList.toggle(
            "active",
            page.id === pageName
        );

    });

    $$(".nav-btn").forEach(button => {

        button.classList.toggle(
            "active",
            button.dataset.page === pageName
        );

    });

    if (window.location.hash !== "#" + pageName) {

        window.location.hash = pageName;
    }

    window.scrollTo(0, 0);

    if (pageName === "tools") {
        loadTools();
    }

    if (pageName === "activity") {
        loadActivity();
    }
}

$$(".nav-btn").forEach(button => {

    button.addEventListener("click", () => {

        showPage(button.dataset.page);

    });
});

$$("[data-go]").forEach(button => {

    button.addEventListener("click", () => {

        showPage(button.dataset.go);

    });
});

window.addEventListener("hashchange", () => {

    const page = window.location.hash.slice(1);

    showPage(page || "overview");

});

// ================= SYSTEM HEALTH =================

async function checkHealth() {

    const status = $("#system-status");
    const dot = $(".status-dot");

    try {

        const data = await apiRequest("/api/health");

        const online = data.status === "online";

        status.textContent = online
            ? "System online"
            : "System offline";

        dot.classList.toggle("online", online);
        dot.classList.toggle("offline", !online);

        $("#tool-count").textContent = data.tools;

    } catch (error) {

        status.textContent = "System offline";

        dot.classList.remove("online");
        dot.classList.add("offline");

        $("#tool-count").textContent = "—";
    }
}

// ================= CHAT MESSAGES =================

function addMessage(role, content) {

    const conversation = $("#conversation");

    const welcome = $(".welcome-message");

    if (welcome) {
        welcome.remove();
    }

    const message = createElement(
        "div",
        "message " + role
    );

    let label = "ContextForge";

    if (role === "user") {
        label = "You";
    }

    if (role === "error") {
        label = "Request failed";
    }

    const heading = createElement(
        "div",
        "message-label",
        label
    );

    const body = createElement(
        "div",
        "message-content",
        formatContent(content)
    );

    message.append(heading, body);

    conversation.appendChild(message);

    conversation.scrollTop =
        conversation.scrollHeight;

    return message;
}

// ================= AI AGENT =================

async function sendQuestion(question) {

    question = question.trim();

    if (!question || isProcessing) {
        return;
    }

    if (question.length > 4000) {

        addMessage(
            "error",
            "Please keep your question under 4000 characters."
        );

        return;
    }

    showPage("studio");

    isProcessing = true;

    const sendButton = $("#send-btn");

    sendButton.disabled = true;
    sendButton.textContent = "Exploring...";

    $("#question").value = "";

    addMessage("user", question);

    const loading = addMessage(
        "assistant",
        "Exploring your connected sources..."
    );

    loading.classList.add("loading-message");

    $("#trace-count").textContent = "—";
    $("#trace-time").textContent = "—";

    $("#execution-trace").replaceChildren(
        createElement(
            "p",
            "empty-state",
            "Agent processing. Execution details will appear when the request completes."
        )
    );

    try {

        const data = await apiRequest("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        loading.remove();

        addMessage("assistant", data.answer);

        renderTrace(data);

        loadActivity();

    } catch (error) {

        loading.remove();

        addMessage("error", error.message);

        $("#execution-trace").replaceChildren(
            createElement(
                "p",
                "empty-state",
                "Execution failed. No completed trace available."
            )
        );

    } finally {

        isProcessing = false;

        sendButton.disabled = false;
        sendButton.textContent = "Ask ContextForge ↗";
    }
}

$("#chat-form").addEventListener("submit", event => {

    event.preventDefault();

    sendQuestion($("#question").value);

});

$("#question").addEventListener("keydown", event => {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendQuestion($("#question").value);
    }
});

// ================= SUGGESTED QUESTIONS =================

$$("[data-prompt]").forEach(button => {

    button.addEventListener("click", () => {

        showPage("studio");

        $("#question").value = button.dataset.prompt;

        $("#question").focus();

    });
});

// ================= GITHUB SOURCE =================

$("#github-form").addEventListener("submit", event => {

    event.preventDefault();

    const username = $("#github-user").value.trim();

    if (!username) {
        return;
    }

    const validUsername =
        /^[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,38})$/;

    if (!validUsername.test(username)) {

        alert("Please enter a valid GitHub username.");

        return;
    }

    sendQuestion(
        "Retrieve the public GitHub profile of " + username
    );
});

// ================= EXECUTION TRACE =================

function renderTrace(data) {

    const trace = $("#execution-trace");

    trace.replaceChildren();

    $("#trace-count").textContent = data.tools_used;

    $("#trace-time").textContent =
        data.execution_time + "s";

    const calls = data.tool_calls || [];

    const results = data.tool_results || [];

    if (calls.length === 0) {

        trace.appendChild(

            createElement(
                "p",
                "empty-state",
                "The agent answered without calling an external tool."
            )
        );

        return;
    }

    calls.forEach((call, index) => {

        const result = results.find(item =>

            item.tool_call_id === call.id

        );

        const item = createElement(
            "div",
            "trace-item"
        );

        const title = createElement(
            "h4",
            "",
            call.name
        );

        let status = "Result unavailable";

        if (result) {

            status = result.status === "error"
                ? "Tool execution error"
                : "Tool returned a response";
        }

        const description = createElement(
            "p",
            "",
            "Tool " + (index + 1) + " · " + status
        );

        const details = document.createElement("details");

        const summary = createElement(
            "summary",
            "",
            "View arguments and result"
        );

        const output = createElement(
            "pre",
            "",
            "ARGUMENTS\n" +
            JSON.stringify(call.arguments, null, 2) +
            "\n\nRESULT\n" +
            (
                result
                    ? formatContent(result.result)
                    : "No result available."
            )
        );

        details.append(summary, output);

        item.append(title, description, details);

        trace.appendChild(item);
    });

    const complete = createElement(
        "div",
        "trace-item"
    );

    complete.append(

        createElement(
            "h4",
            "",
            "Response generated"
        ),

        createElement(
            "p",
            "",
            "Total execution: " + data.execution_time + "s"
        )

    );

    trace.appendChild(complete);
}

// ================= TOOL CATEGORIES =================

function getCategory(name) {

    if (name.startsWith("github_")) {
        return "github";
    }

    if (name.startsWith("database_")) {
        return "database";
    }

    if (name.includes("project_file")) {
        return "files";
    }

    return "system";
}

const categoryLabels = {

    github: "GitHub",

    database: "Database",

    files: "Workspace",

    system: "System"
};

// ================= LOAD MCP TOOLS =================

async function loadTools() {

    try {

        const data = await apiRequest("/api/tools");

        registeredTools = data.tools || [];

        renderTools();

    } catch (error) {

        $("#tools-grid").replaceChildren(

            createElement(
                "p",
                "empty-state",
                "Unable to load MCP tools."
            )

        );
    }
}

function renderTools() {

    const grid = $("#tools-grid");

    const search = $("#tool-search")
        .value.toLowerCase().trim();

    const filter = $("#tool-filter").value;

    grid.replaceChildren();

    const filtered = registeredTools.filter(tool => {

        const category = getCategory(tool.name);

        const searchableText = (
            tool.name + " " + (tool.description || "")
        ).toLowerCase();

        const matchesSearch =
            searchableText.includes(search);

        const matchesCategory =
            filter === "all" || category === filter;

        return matchesSearch && matchesCategory;

    });

    if (filtered.length === 0) {

        grid.appendChild(

            createElement(
                "p",
                "empty-state",
                "No matching tools found."
            )

        );

        return;
    }

    filtered.forEach(tool => {

        const card = createElement(
            "article",
            "tool-card"
        );

        const category = getCategory(tool.name);

        card.append(

            createElement(
                "span",
                "tool-category",
                categoryLabels[category]
            ),

            createElement(
                "h3",
                "",
                tool.name
            ),

            createElement(
                "p",
                "",
                tool.description || "MCP tool"
            )

        );

        grid.appendChild(card);
    });
}

$("#tool-search").addEventListener(
    "input",
    renderTools
);

$("#tool-filter").addEventListener(
    "change",
    renderTools
);

// ================= ACTIVITY JOURNAL =================

async function loadActivity() {

    const body = $("#activity-body");

    try {

        const data = await apiRequest("/api/activity");

        $("#activity-count").textContent =
            data.total + " completed requests";

        body.replaceChildren();

        const entries = data.activity || [];

        if (entries.length === 0) {

            const row = document.createElement("tr");

            const cell = createElement(
                "td",
                "",
                "No completed requests yet."
            );

            cell.colSpan = 5;

            row.appendChild(cell);

            body.appendChild(row);

            return;
        }

        entries.forEach(entry => {

            const row = document.createElement("tr");

            const tools = (entry.tools || []).join(", ");

            row.append(

                createElement(
                    "td",
                    "",
                    entry.question
                ),

                createElement(
                    "td",
                    "",
                    tools || "No tools used"
                ),

                createElement(
                    "td",
                    "",
                    entry.execution_time + "s"
                ),

                createElement(
                    "td",
                    "activity-status",
                    entry.status
                ),

                createElement(
                    "td",
                    "",
                    entry.timestamp
                )

            );

            body.appendChild(row);
        });

    } catch (error) {

        body.replaceChildren();

        const row = document.createElement("tr");

        const cell = createElement(
            "td",
            "",
            "Unable to load activity."
        );

        cell.colSpan = 5;

        row.appendChild(cell);

        body.appendChild(row);
    }
}

$("#refresh-activity").addEventListener(
    "click",
    loadActivity
);

// ================= INITIALIZATION =================

checkHealth();

loadTools();

showPage(
    window.location.hash.slice(1) || "overview"
);

setInterval(checkHealth, 30000);
