/* ---------- WEBSOCKET STATE ---------- */

let realtimeSocket = null;
let realtimeRevenue = 0;
let realtimeSalesCount = 0;
let realtimeEventCount = 0;
let realtimeStartTime = null;
let connectionTimer = null;
let liveRevenueLabels = [];
let liveRevenueValues = [];


/* ---------- INITIALIZATION ---------- */

document.addEventListener("DOMContentLoaded", () => {
    const connectButton = document.getElementById("connectButton");
    const disconnectButton = document.getElementById("disconnectButton");
    const sendButton = document.getElementById("sendTestButton");
    const clearButton = document.getElementById("clearLogsButton");

    const urlInput = document.getElementById("websocketUrl");

    if (!connectButton) {
        return;
    }

    if (urlInput && !urlInput.value) {
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        urlInput.value = `${protocol}//${window.location.host}/ws/realtime`;
    }

    connectButton.addEventListener("click", connectWebSocket);

    disconnectButton?.addEventListener("click", disconnectWebSocket);

    sendButton?.addEventListener("click", sendTestMessage);

    clearButton?.addEventListener("click", clearEventLogs);

    updateConnectionStatus("disconnected");

    addEventLog("Real-time monitoring initialized.");
});


/* ---------- CONNECT WEBSOCKET ---------- */

function connectWebSocket() {
    if (
        realtimeSocket &&
        (
            realtimeSocket.readyState === WebSocket.OPEN ||
            realtimeSocket.readyState === WebSocket.CONNECTING
        )
    ) {
        addEventLog("WebSocket is already connected or connecting.");
        return;
    }

    const urlInput = document.getElementById("websocketUrl");
    const url = urlInput?.value.trim();

    if (!url) {
        addEventLog("ERROR: WebSocket URL is required.");
        return;
    }

    try {
        realtimeSocket = new WebSocket(url);

        updateConnectionStatus("connecting");
        addEventLog(`Connecting to ${url}`);

        realtimeSocket.onopen = () => {
            realtimeStartTime = Date.now();

            updateConnectionStatus("connected");
            addEventLog("WebSocket connection established.");

            startConnectionTimer();
        };

        realtimeSocket.onmessage = (event) => {
            handleWebSocketMessage(event.data);
        };

        realtimeSocket.onerror = () => {
            addEventLog("WebSocket connection error.");
        };

        realtimeSocket.onclose = (event) => {
            updateConnectionStatus("disconnected");
            stopConnectionTimer();

            addEventLog(
                `WebSocket disconnected. Code: ${event.code}`
            );

            realtimeSocket = null;
        };

    } catch (error) {
        updateConnectionStatus("disconnected");
        addEventLog(`Connection failed: ${error.message}`);
    }
}


/* ---------- DISCONNECT WEBSOCKET ---------- */

function disconnectWebSocket() {
    if (!realtimeSocket) {
        addEventLog("No active WebSocket connection.");
        return;
    }

    if (
        realtimeSocket.readyState === WebSocket.OPEN ||
        realtimeSocket.readyState === WebSocket.CONNECTING
    ) {
        realtimeSocket.close(1000, "Client disconnected");
    }
}


/* ---------- UPDATE CONNECTION STATUS ---------- */

function updateConnectionStatus(status) {
    const statusElement = document.getElementById("connectionStatus");
    const indicator = document.getElementById("connectionIndicator");

    const connectButton = document.getElementById("connectButton");
    const disconnectButton = document.getElementById("disconnectButton");
    const sendButton = document.getElementById("sendTestButton");

    if (statusElement) {
        const labels = {
            connected: "Connected",
            disconnected: "Disconnected",
            connecting: "Connecting..."
        };

        statusElement.textContent = labels[status] || status;
        statusElement.prepend(" ");
    }

    if (indicator) {
        indicator.className = "connection-indicator";

        if (status === "connected") {
            indicator.classList.add("connected");
        } else if (status === "disconnected") {
            indicator.classList.add("disconnected");
        }
    }

    if (connectButton) {
        connectButton.disabled =
            status === "connected" || status === "connecting";
    }

    if (disconnectButton) {
        disconnectButton.disabled = status !== "connected";
    }

    if (sendButton) {
        sendButton.disabled = status !== "connected";
    }
}


/* ---------- HANDLE INCOMING MESSAGE ---------- */

function handleWebSocketMessage(rawMessage) {
    let message;

    try {
        message = JSON.parse(rawMessage);
    } catch (error) {
        message = {
            type: "message",
            message: rawMessage
        };
    }

    realtimeEventCount++;

    updateMetric("liveEventCount", realtimeEventCount);

    updateLastMessageTime();

    addEventLog(
        `Received: ${JSON.stringify(message)}`
    );

    processRealtimeEvent(message);
}


/* ---------- PROCESS REALTIME EVENT ---------- */

function processRealtimeEvent(message) {
    const eventType = String(
        message.type || message.event || ""
    ).toLowerCase();

    const payload = message.data || message;

    if (
        eventType.includes("sale") ||
        eventType.includes("revenue") ||
        payload.amount !== undefined ||
        payload.total_amount !== undefined
    ) {
        processSalesEvent(payload);
    }

    addActivityItem(message);
}


/* ---------- PROCESS SALES EVENT ---------- */

function processSalesEvent(data) {
    const amount = Number(
        data.amount ??
        data.total_amount ??
        data.revenue ??
        data.total ??
        0
    );

    if (Number.isFinite(amount)) {
        realtimeRevenue += amount;
    }

    realtimeSalesCount++;

    updateMetric("liveRevenue", formatCurrency(realtimeRevenue));

    updateMetric("liveSalesCount", realtimeSalesCount);

    const now = new Date();

    liveRevenueLabels.push(
        now.toLocaleTimeString()
    );

    liveRevenueValues.push(realtimeRevenue);

    if (liveRevenueLabels.length > 15) {
        liveRevenueLabels.shift();
        liveRevenueValues.shift();
    }

    if (typeof renderLiveRevenueChart === "function") {
        renderLiveRevenueChart(
            liveRevenueLabels,
            liveRevenueValues
        );
    }
}


/* ---------- UPDATE METRIC ---------- */

function updateMetric(elementId, value) {
    const element = document.getElementById(elementId);

    if (element) {
        element.textContent = value;
    }
}


/* ---------- UPDATE LAST MESSAGE TIME ---------- */

function updateLastMessageTime() {
    const element = document.getElementById("lastMessageTime");

    if (element) {
        element.textContent = new Date().toLocaleTimeString();
    }
}


/* ---------- ADD EVENT LOG ---------- */

function addEventLog(message) {
    const logContainer = document.getElementById("eventLog");

    if (!logContainer) {
        console.log(message);
        return;
    }

    const entry = document.createElement("p");

    entry.textContent =
        `[${new Date().toLocaleTimeString()}] ${message}`;

    logContainer.appendChild(entry);

    logContainer.scrollTop = logContainer.scrollHeight;

    updateLogCount();
}


/* ---------- UPDATE LOG COUNT ---------- */

function updateLogCount() {
    const logContainer = document.getElementById("eventLog");
    const countElement = document.getElementById("logCount");

    if (!logContainer || !countElement) {
        return;
    }

    const count = logContainer.querySelectorAll("p").length;

    countElement.textContent = `${count} Events`;
}


/* ---------- CLEAR EVENT LOGS ---------- */

function clearEventLogs() {
    const logContainer = document.getElementById("eventLog");

    if (!logContainer) {
        return;
    }

    logContainer.innerHTML = "";

    addEventLog("Event logs cleared.");
}


/* ---------- ADD LIVE ACTIVITY ---------- */

function addActivityItem(message) {
    const container = document.getElementById("liveActivityList");

    if (!container) {
        return;
    }

    const emptyMessage = document.getElementById("noActivityMessage");

    if (emptyMessage) {
        emptyMessage.remove();
    }

    const item = document.createElement("div");

    item.className = "activity-item";

    const title = document.createElement("strong");

    title.textContent =
        message.type || message.event || "New Event";

    const description = document.createElement("p");

    description.className = "mb-1";

    description.textContent =
        message.message ||
        JSON.stringify(message.data || message);

    const time = document.createElement("small");

    time.className = "text-muted";

    time.textContent = new Date().toLocaleTimeString();

    item.appendChild(title);
    item.appendChild(description);
    item.appendChild(time);

    container.prepend(item);

    while (container.children.length > 30) {
        container.removeChild(container.lastElementChild);
    }
}


/* ---------- SEND TEST MESSAGE ---------- */

function sendTestMessage() {
    const input = document.getElementById("testMessage");
    const status = document.getElementById("testMessageStatus");

    if (
        !realtimeSocket ||
        realtimeSocket.readyState !== WebSocket.OPEN
    ) {
        if (status) {
            status.textContent = "Connect to WebSocket first.";
        }

        return;
    }

    const message = input?.value.trim();

    if (!message) {
        if (status) {
            status.textContent = "Enter a test message.";
        }

        return;
    }

    try {
        realtimeSocket.send(JSON.stringify({
            type: "test",
            message: message,
            timestamp: new Date().toISOString()
        }));

        if (status) {
            status.textContent = "Test message sent.";
        }

        addEventLog("Test message sent to WebSocket server.");

    } catch (error) {
        if (status) {
            status.textContent = `Send failed: ${error.message}`;
        }
    }
}


/* ---------- CONNECTION TIMER ---------- */

function startConnectionTimer() {
    stopConnectionTimer();

    connectionTimer = setInterval(() => {
        if (!realtimeStartTime) {
            return;
        }

        const elapsedSeconds = Math.floor(
            (Date.now() - realtimeStartTime) / 1000
        );

        const minutes = String(
            Math.floor(elapsedSeconds / 60)
        ).padStart(2, "0");

        const seconds = String(
            elapsedSeconds % 60
        ).padStart(2, "0");

        updateMetric(
            "connectionDuration",
            `${minutes}:${seconds}`
        );

    }, 1000);
}


/* ---------- STOP CONNECTION TIMER ---------- */

function stopConnectionTimer() {
    if (connectionTimer) {
        clearInterval(connectionTimer);
        connectionTimer = null;
    }
}


/* ---------- CLEANUP ---------- */

window.addEventListener("beforeunload", () => {
    stopConnectionTimer();

    if (
        realtimeSocket &&
        realtimeSocket.readyState === WebSocket.OPEN
    ) {
        realtimeSocket.close(1000, "Page closed");
    }
});