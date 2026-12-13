
"use strict";

/* ========================================
   LEXORA - Application State
======================================== */

const state = {
    selectedFile: null,
    language: "en",
    pages: [],
    analysis: null,
    documentInfo: null,
    activeSection: "summary",
    completedTasks: new Set(),
    chatMessages: [],
    isChatLoading: false,
    isLoading: false
};

const ALLOWED_EXTENSIONS = [
    "pdf",
    "jpg",
    "jpeg",
    "png"
];

const MAX_FILE_SIZE = 10 * 1024 * 1024;


/* ========================================
   DOM Elements
======================================== */

const elements = {
    uploadForm: document.getElementById("upload-form"),
    fileInput: document.getElementById("document"),
    dropZone: document.getElementById("drop-zone"),
    browseButton: document.getElementById("browse-button"),

    selectedFile: document.getElementById("selected-file"),
    fileName: document.getElementById("file-name"),
    fileSize: document.getElementById("file-size"),
    removeFile: document.getElementById("remove-file"),

    uploadError: document.getElementById("upload-error"),
    uploadStatus: document.getElementById("upload-status"),
    analyzeButton: document.getElementById("analyze-button"),
languageOptions: document.querySelectorAll(
    'input[name="language"]'
),

uploadCard: document.getElementById("upload-section"),

processingPanel: document.getElementById("processing-panel"),

processingTitle: document.getElementById("processing-title"),

processingDescription: document.getElementById(
    "processing-description"
),

stepExtraction: document.getElementById("step-extraction"),

stepAnalysis: document.getElementById("step-analysis"),

stepComplete: document.getElementById("step-complete"),

analysisSuccess: document.getElementById("analysis-success"),


analysisSuccessDetails: document.getElementById(
    "analysis-success-details"
),

landingPage: document.getElementById("landing-page"),

dashboard: document.getElementById("dashboard"),

documentType: document.getElementById("document-type"),

dashboardFilename: document.getElementById(
    "dashboard-filename"
),

dashboardPageCount: document.getElementById(
    "dashboard-page-count"
),

dashboardLanguage: document.getElementById(
    "dashboard-language"
),

newDocumentButton: document.getElementById(
    "new-document-button"
),

datesCount: document.getElementById("dates-count"),

amountsCount: document.getElementById("amounts-count"),

obligationsCount: document.getElementById(
    "obligations-count"
),

warningsCount: document.getElementById("warnings-count"),

workspaceLinks: document.querySelectorAll(
    ".workspace-link"
),

sectionTitle: document.getElementById("section-title"),

sectionDescription: document.getElementById(
    "section-description"
),

sectionCount: document.getElementById("section-count"),

findingsList: document.getElementById("findings-list"),

chatPanel: document.getElementById("chat-panel"),

chatMessages: document.getElementById("chat-messages"),

chatForm: document.getElementById("chat-form"),

chatQuestion: document.getElementById("chat-question"),

chatSendButton: document.getElementById("chat-send-button"),

chatLoading: document.getElementById("chat-loading"),

chatError: document.getElementById("chat-error"),

chatCharacterCount: document.getElementById("chat-character-count"),

suggestedQuestions: document.getElementById("suggested-questions"),

suggestionButtons: document.querySelectorAll(".suggestion-button")


};


/* ========================================
   Utility Functions
======================================== */

function formatFileSize(bytes) {

    if (bytes < 1024) {
        return `${bytes} B`;
    }

    if (bytes < 1024 * 1024) {
        return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}


function showError(message) {

    elements.uploadError.textContent = message;
    elements.uploadError.hidden = false;
}


function clearError() {

    elements.uploadError.textContent = "";
    elements.uploadError.hidden = true;
}


function setStatus(message) {

    elements.uploadStatus.textContent = message;
}


/* ========================================
   Client-Side File Validation
======================================== */

function validateFile(file) {

    if (!file) {
        return "Please select a document.";
    }

    const extension = file.name.includes(".")
        ? file.name.split(".").pop().toLowerCase()
        : "";

    if (!ALLOWED_EXTENSIONS.includes(extension)) {

        return "Unsupported file format. " +
               "Please upload a PDF, JPG, JPEG or PNG.";
    }

    if (file.size === 0) {

        return "The selected file is empty.";
    }

    if (file.size >= MAX_FILE_SIZE) {

        return "Please select a file smaller than 10 MB.";
    }

    return null;
}


/* ========================================
   File Selection
======================================== */

function handleFileSelection(file) {

    if (state.isLoading) {
        return;
    }

    resetAnalysisState();

    clearError();

    const error = validateFile(file);

    if (error) {

        clearSelectedFile();
        showError(error);

        return;
    }

    state.selectedFile = file;

    elements.fileName.textContent = file.name;
    elements.fileSize.textContent = formatFileSize(file.size);

    elements.selectedFile.hidden = false;
    elements.analyzeButton.disabled = false;

    setStatus("Document selected. Ready for analysis.");
}


function clearSelectedFile() {

    if (state.isLoading) {
        return;
    }

    resetAnalysisState();

    state.selectedFile = null;

    elements.fileInput.value = "";
    elements.fileName.textContent = "";
    elements.fileSize.textContent = "";

    elements.selectedFile.hidden = true;
    elements.analyzeButton.disabled = true;

    clearError();

    setStatus("Select a document to get started.");
}


/* ========================================
   Drag and Drop
======================================== */

function initializeDragAndDrop() {

    const dropZone = elements.dropZone;

    ["dragenter", "dragover", "dragleave", "drop"]
        .forEach(eventName => {

            dropZone.addEventListener(eventName, event => {
                event.preventDefault();
                event.stopPropagation();
            });

        });

    ["dragenter", "dragover"]
        .forEach(eventName => {

            dropZone.addEventListener(eventName, () => {
                dropZone.classList.add("drag-over");
            });

        });

    ["dragleave", "drop"]
        .forEach(eventName => {

            dropZone.addEventListener(eventName, () => {
                dropZone.classList.remove("drag-over");
            });

        });

    dropZone.addEventListener("drop", event => {

    if (state.isLoading) {
        return;
    }

    const files = event.dataTransfer.files;

        if (files.length !== 1) {

            clearSelectedFile();

            showError(
                "Please upload one document at a time."
            );

            return;
        }

        elements.fileInput.value = "";

        handleFileSelection(files[0]);

    });

    // Prevent accidental browser navigation
    // when a file is dropped outside the upload area.

    window.addEventListener("dragover", event => {

        if (event.dataTransfer.types.includes("Files")) {
            event.preventDefault();
        }

    });

    window.addEventListener("drop", event => {

        if (event.dataTransfer.types.includes("Files")) {
            event.preventDefault();
        }

    });

}


/* ========================================
   Language Selection
======================================== */

function initializeLanguageSelection() {

    elements.languageOptions.forEach(option => {

        option.addEventListener("change", event => {

            state.language = event.target.value;
            resetAnalysisState();

            if (state.selectedFile) {

                setStatus(
                    "Document selected. Ready for analysis."
                );

            }

            console.log(
                "Selected language:",
                state.language
            );

        });

    });

}


/* ========================================
   API Communication
======================================== */

async function apiRequest(url, options) {

    let response;

    try {

        response = await fetch(url, options);

    } catch (error) {

        throw new Error(
            "Unable to connect to the server. " +
            "Please check your connection and try again."
        );
    }

    let data;

    try {

        data = await response.json();

    } catch (error) {

        throw new Error(
            `Unexpected server response (${response.status}). ` +
            "Please try again."
        );
    }

    if (!response.ok) {

        throw new Error(
            data.error || "Something went wrong. Please try again."
        );
    }

    return data;
}


async function uploadDocument(file) {

    const formData = new FormData();

    formData.append("document", file);

    return await apiRequest("/upload", {
        method: "POST",
        body: formData
    });
}


async function analyzeDocument(pages, language) {

    return await apiRequest("/analyze", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            pages: pages,
            language: language
        })

    });
}


/* ========================================
   Processing State
======================================== */

function setLoading(isLoading) {

    state.isLoading = isLoading;

    elements.uploadCard.classList.toggle(
        "is-loading",
        isLoading
    );

    elements.uploadForm.setAttribute(
        "aria-busy",
        String(isLoading)
    );

    elements.analyzeButton.disabled =
        isLoading || !state.selectedFile;

    elements.browseButton.disabled = isLoading;
    elements.fileInput.disabled = isLoading;
    elements.removeFile.disabled = isLoading;

    elements.languageOptions.forEach(option => {

        option.disabled = isLoading;

    });
}


function updateProcessingStep(currentStep) {

    const steps = [
        elements.stepExtraction,
        elements.stepAnalysis,
        elements.stepComplete
    ];

    steps.forEach((step, index) => {

        step.classList.remove("active", "completed");

        const indicator = step.querySelector(
            ".step-indicator"
        );

        indicator.textContent = index + 1;

        if (index < currentStep) {

            step.classList.add("completed");
            indicator.textContent = "âœ“";

        } else if (index === currentStep) {

            step.classList.add("active");

        }

    });
}


function showProcessing(title, description, step) {

    elements.processingPanel.hidden = false;

    elements.processingTitle.textContent = title;

    elements.processingDescription.textContent =
        description;

    updateProcessingStep(step);
}


function hideProcessing() {

    elements.processingPanel.hidden = true;
}


function resetAnalysisState() {

    state.pages = [];
    state.analysis = null;

    state.documentInfo = null;
    state.activeSection = "summary";

    state.completedTasks.clear();
    resetChatInterface();

    elements.analysisSuccess.hidden = true;

    elements.analysisSuccessDetails.textContent = "";

    hideProcessing();
}


/* ========================================
   Dashboard Configuration
======================================== */

const SECTION_CONFIG = {

    summary: {
        title: "Plain-language summary",
        description:
            "Understand the main points of your document.",
        empty:
            "No summary points were returned."
    },

    important_dates: {
        title: "Important dates",
        description:
            "Deadlines, expiry dates and important time periods.",
        empty:
            "No important dates were identified in this document."
    },

    amounts: {
        title: "Financial amounts",
        description:
            "Payments, fees, deposits and financial penalties.",
        empty:
            "No financial amounts were identified in this document."
    },

    obligations: {
        title: "Your responsibilities",
        description:
            "Understand the actions and responsibilities described.",
        empty:
            "No obligations were identified in this document."
    },

    consequences: {
        title: "Consequences",
        description:
            "Understand what may happen if requirements are not met.",
        empty:
            "No specific consequences were identified."
    },

    warnings: {
    title: "Important warnings",
    description:
        "Conditions and risks that deserve your attention.",
    empty:
        "No specific warnings were identified. " +
        "Always review the original document."
    },

    checklist: {
    title: "Your action checklist",
    description:
        "Track the actions you need to complete.",
    empty:
        "No specific action items were identified."
    },

    chat: {
        title: "Ask your document",
        description:
            "Get answers supported by original document evidence.",
        empty: ""
    }

};


function getFindings(section) {

    const findings = state.analysis?.[section];

    return Array.isArray(findings)
        ? findings
        : [];
}


/* ========================================
   Source Evidence Component
======================================== */

function createSourceEvidence(sources) {

    const references = Array.isArray(sources)
        ? sources
        : [];

    const details = document.createElement("details");

    details.className = "source-evidence";

    const summary = document.createElement("summary");

    summary.textContent =
        `View source evidence (${references.length})`;

    details.appendChild(summary);

    const sourceList = document.createElement("div");

    sourceList.className = "source-list";

    if (references.length === 0) {

        const message = document.createElement("p");

        message.textContent =
            "No source reference was returned.";

        sourceList.appendChild(message);

    }

    references.forEach(source => {

        const sourceCard = document.createElement("div");

        sourceCard.className = "source-quote";

        const location = document.createElement("span");

        location.className = "source-location";

        location.textContent =
            `Page ${source.page_number} Â· ` +
            `Line ${source.line_number}`;

        const quote = document.createElement("blockquote");

        quote.textContent = source.quote;

        sourceCard.appendChild(location);
        sourceCard.appendChild(quote);

        sourceList.appendChild(sourceCard);

    });

    details.appendChild(sourceList);

    return details;
}


/* ========================================
   Analysis Finding Components
======================================== */

function createFindingCard(finding, section, index) {

    const card = document.createElement("article");

    card.className = "finding-card";

    card.lang = state.analysis?.language || state.language;

    let title = "";

    switch (section) {

        case "summary":

            title = state.language === "te"
                ? `à°…à°‚à°¶à°‚ ${index + 1}`
                : `Key point ${index + 1}`;

            break;

        case "important_dates":

            title = finding.date;

            card.classList.add("date-card");

            break;

        case "amounts":

            title = finding.amount;

            card.classList.add("amount-card");

            break;

        case "warnings":

            title = finding.title;

            card.classList.add("warning-card");

            break;

        case "consequences":

            title = finding.title;

            card.classList.add("consequence-card");

            break;

        default:

            title = finding.title;

    }

    if (title) {

        const heading = document.createElement("h3");

        heading.textContent = title;

        card.appendChild(heading);

    }

    const explanation = document.createElement("p");

    explanation.textContent = finding.explanation || "";

    card.appendChild(explanation);

    const evidence = createSourceEvidence(
        finding.sources
    );

    // Evidence labels are in English.
    // Original quotations remain unchanged.

    evidence.lang = "en";

    evidence.querySelectorAll("blockquote")
        .forEach(quote => {
            quote.removeAttribute("lang");
        });

    card.appendChild(evidence);

    return card;
}


function createEmptyState(message) {

    const emptyState = document.createElement("div");

    emptyState.className = "empty-state";

    const heading = document.createElement("h3");

    heading.textContent = "No findings";

    const description = document.createElement("p");

    description.textContent = message;

    emptyState.appendChild(heading);

    emptyState.appendChild(description);

    return emptyState;
}

/* ========================================
   Interactive Action Checklist
======================================== */

function createChecklistProgress() {

    const progress = document.createElement("div");

    progress.className = "checklist-progress";

    const heading = document.createElement("div");

    heading.className = "progress-heading";

    const title = document.createElement("h3");

    title.textContent = "Your progress";

    const percentage = document.createElement("span");

    percentage.id = "checklist-percentage";
    percentage.className = "progress-percentage";

    heading.appendChild(title);
    heading.appendChild(percentage);

    const track = document.createElement("div");

    track.id = "checklist-progress-track";
    track.className = "progress-track";

    track.setAttribute("role", "progressbar");
    track.setAttribute("aria-label", "Checklist progress");
    track.setAttribute("aria-valuemin", "0");
    track.setAttribute("aria-valuemax", "100");
    track.setAttribute("aria-valuenow", "0");

    const fill = document.createElement("div");

    fill.id = "checklist-progress-fill";
    fill.className = "progress-fill";

    track.appendChild(fill);

    const caption = document.createElement("p");

    caption.id = "checklist-progress-caption";
    caption.className = "progress-caption";

    caption.setAttribute("aria-live", "polite");

    progress.appendChild(heading);
    progress.appendChild(track);
    progress.appendChild(caption);

    return progress;
}

function updateChecklistProgress() {

    const total = getFindings("checklist").length;

    const completed = state.completedTasks.size;

    const remaining = total - completed;

    const percentage = total === 0
        ? 0
        : Math.round((completed / total) * 100);

    const percentageElement = document.getElementById(
        "checklist-percentage"
    );

    const progressTrack = document.getElementById(
        "checklist-progress-track"
    );

    const progressFill = document.getElementById(
        "checklist-progress-fill"
    );

    const caption = document.getElementById(
        "checklist-progress-caption"
    );

    if (
        !percentageElement ||
        !progressTrack ||
        !progressFill ||
        !caption
    ) {
        return;
    }

    percentageElement.textContent = `${percentage}%`;

    progressFill.style.width = `${percentage}%`;

    progressTrack.setAttribute(
        "aria-valuenow",
        String(percentage)
    );

    caption.textContent =
        `${completed} of ${total} tasks completed Â· ` +
        `${remaining} remaining`;
}

function createChecklistCard(item, index) {

    const card = document.createElement("article");

    card.className = "checklist-card";

    const header = document.createElement("div");

    header.className = "checklist-task-header";

    const label = document.createElement("label");

    label.className = "checklist-task-label";

    const checkbox = document.createElement("input");

    checkbox.type = "checkbox";
    checkbox.className = "checklist-checkbox";

    checkbox.checked = state.completedTasks.has(index);

    const action = document.createElement("span");

    action.className = "checklist-action";
    action.textContent = item.action;

    action.lang = state.language;

    label.appendChild(checkbox);
    label.appendChild(action);

    const priority = document.createElement("span");

    const allowedPriorities = ["high", "medium", "low"];

    const priorityValue = allowedPriorities.includes(
        item.priority
    )
        ? item.priority
        : "unknown";

    priority.className =
        `priority-badge priority-${priorityValue}`;

    priority.textContent =
        `${priorityValue.toUpperCase()} PRIORITY`;

    header.appendChild(label);
    header.appendChild(priority);

    card.appendChild(header);

    const deadline = document.createElement("p");

    deadline.className = "checklist-deadline";

    deadline.textContent = item.deadline
        ? `Deadline: ${item.deadline}`
        : "Deadline: Not specified in the document";

    card.appendChild(deadline);

    card.appendChild(
        createSourceEvidence(item.sources)
    );

    card.classList.toggle(
        "completed",
        checkbox.checked
    );

    checkbox.addEventListener("change", () => {

        if (checkbox.checked) {

            state.completedTasks.add(index);

        } else {

            state.completedTasks.delete(index);

        }

        card.classList.toggle(
            "completed",
            checkbox.checked
        );

        updateChecklistProgress();

    });

    return card;
}

function renderChecklist(items) {

    elements.findingsList.appendChild(
        createChecklistProgress()
    );

    items.forEach((item, index) => {

        const card = createChecklistCard(
            item,
            index
        );

        elements.findingsList.appendChild(card);

    });

    updateChecklistProgress();
}

/* ========================================
   Analysis Section Rendering
======================================== */

/* ========================================
   Document-Grounded Chat
======================================== */

async function askDocumentQuestion(question) {

    return await apiRequest("/chat", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            pages: state.pages,
            question: question,
            language: state.language
        })

    });
}


function createChatMessage(message) {

    const wrapper = document.createElement("div");

    wrapper.className =
        `chat-message ${message.role}`;

    const label = document.createElement("span");

    label.className = "chat-message-label";

    label.textContent =
        message.role === "user"
            ? "You"
            : "LEXORA";

    const bubble = document.createElement("div");

    bubble.className = "chat-bubble";

    if (
        message.role === "assistant" &&
        message.answerFound === false
    ) {

        wrapper.classList.add("not-found");

        const status = document.createElement("span");

        status.className = "chat-answer-status";

        status.textContent =
            "Information not found in the document";

        bubble.appendChild(status);
    }

    const content = document.createElement("p");

    content.textContent = message.content;

    if (message.role === "assistant") {

        content.lang = state.language;

    }

    bubble.appendChild(content);

    if (
        message.role === "assistant" &&
        Array.isArray(message.sources) &&
        message.sources.length > 0
    ) {

        bubble.appendChild(
            createSourceEvidence(message.sources)
        );

    }

    wrapper.appendChild(label);
    wrapper.appendChild(bubble);

    return wrapper;
}


function scrollChatToBottom() {

    elements.chatMessages.scrollTop =
        elements.chatMessages.scrollHeight;

}


function renderChatMessages() {

    elements.chatMessages.replaceChildren();

    if (state.chatMessages.length === 0) {

        const welcomeMessage = {

            role: "assistant",

            content: state.language === "te"
                ? "à°¨à°®à°¸à±à°•à°¾à°°à°‚! à°®à±€ à°ªà°¤à±à°°à°‚ à°—à±à°°à°¿à°‚à°šà°¿ à°¨à°¨à±à°¨à± à°ªà±à°°à°¶à±à°¨à°²à± à°…à°¡à°—à°‚à°¡à°¿."
                : "Hello! Ask me anything about your uploaded document. I will use the document to support my answers.",

            sources: []

        };

        elements.chatMessages.appendChild(
            createChatMessage(welcomeMessage)
        );

    } else {

        state.chatMessages.forEach(message => {

            elements.chatMessages.appendChild(
                createChatMessage(message)
            );

        });

    }

    elements.suggestedQuestions.hidden =
        state.chatMessages.length > 0;

    scrollChatToBottom();
}


function updateChatCharacterCount() {

    elements.chatCharacterCount.textContent =
        `${elements.chatQuestion.value.length}/1000`;

}


function clearChatError() {

    elements.chatError.textContent = "";

    elements.chatError.hidden = true;

}


function setChatLoading(isLoading) {

    state.isChatLoading = isLoading;

    elements.chatLoading.hidden = !isLoading;

    elements.chatSendButton.disabled = isLoading;

    elements.chatQuestion.disabled = isLoading;

    elements.newDocumentButton.disabled = isLoading;

    elements.chatForm.setAttribute(
        "aria-busy",
        String(isLoading)
    );

    elements.suggestionButtons.forEach(button => {

        button.disabled = isLoading;

    });
}


async function handleChatSubmit(event) {

    event.preventDefault();

    if (state.isChatLoading || !state.analysis) {
        return;
    }

    clearChatError();

    const question =
        elements.chatQuestion.value.trim();

    if (!question || question.length > 1000) {

        elements.chatError.textContent =
            "Please enter a question between 1 and 1000 characters.";

        elements.chatError.hidden = false;

        return;
    }

    state.chatMessages.push({

        role: "user",
        content: question

    });

    elements.chatQuestion.value = "";

    updateChatCharacterCount();

    renderChatMessages();

    setChatLoading(true);

    try {

        const result =
            await askDocumentQuestion(question);

        if (
            !result.chat ||
            typeof result.chat.answer !== "string" ||
            typeof result.chat.answer_found !== "boolean" ||
            !Array.isArray(result.chat.sources)
        ) {

            throw new Error(
                "The server returned an invalid chat response."
            );

        }

        state.chatMessages.push({

            role: "assistant",

            content: result.chat.answer,

            answerFound: result.chat.answer_found,

            sources: result.chat.sources

        });

        renderChatMessages();

    } catch (error) {

        console.error("LEXORA chat error:", error);

        state.chatMessages.pop();

        elements.chatQuestion.value = question;

        updateChatCharacterCount();

        renderChatMessages();

        elements.chatError.textContent =
            error.message ||
            "Unable to answer your question. Please try again.";

        elements.chatError.hidden = false;

    } finally {

        setChatLoading(false);

        if (!elements.chatPanel.hidden) {

            elements.chatQuestion.focus();

        }

    }
}


function resetChatInterface() {

    state.chatMessages = [];

    elements.chatMessages.replaceChildren();

    elements.chatQuestion.value = "";

    elements.suggestedQuestions.hidden = false;

    clearChatError();

    updateChatCharacterCount();

    setChatLoading(false);
}


function initializeChat() {

    elements.chatForm.addEventListener(
        "submit",
        handleChatSubmit
    );

    elements.chatQuestion.addEventListener(
        "input",
        updateChatCharacterCount
    );

    // Enter to send, Shift + Enter for a new line

    elements.chatQuestion.addEventListener(
        "keydown",
        event => {

            if (
                event.key === "Enter" &&
                !event.shiftKey &&
                !event.isComposing
            ) {

                event.preventDefault();

                if (
                    !state.isChatLoading &&
                    elements.chatQuestion.value.trim()
                ) {

                    elements.chatForm.requestSubmit();

                }

            }

        }
    );

    elements.suggestionButtons.forEach(button => {

        button.addEventListener("click", () => {

            if (state.isChatLoading) {
                return;
            }

            elements.chatQuestion.value =
                button.dataset.question;

            updateChatCharacterCount();

            elements.chatQuestion.focus();

        });

    });
}

function renderAnalysisSection(section) {

    if (!state.analysis || !SECTION_CONFIG[section]) {
        return;
    }

    state.activeSection = section;

    const config = SECTION_CONFIG[section];

    elements.sectionTitle.textContent = config.title;

    elements.sectionDescription.textContent =
        config.description;

    elements.workspaceLinks.forEach(link => {

        const isActive =
            link.dataset.section === section;

        link.classList.toggle("active", isActive);

        link.setAttribute(
            "aria-pressed",
            String(isActive)
        );

    });

    // Control chat and findings visibility

    const isChatSection = section === "chat";

    elements.chatPanel.hidden = !isChatSection;

    elements.findingsList.hidden = isChatSection;

    elements.sectionCount.hidden = isChatSection;

    elements.findingsList.replaceChildren();

    // Render document-grounded chat

    if (isChatSection) {

        renderChatMessages();

        return;
    }

    // Retrieve analysis findings

    const findings = getFindings(section);

    elements.sectionCount.textContent =
        section === "checklist"
            ? `${findings.length} action(s)`
            : `${findings.length} finding(s)`;

    // Handle empty results

    if (findings.length === 0) {

        elements.findingsList.appendChild(
            createEmptyState(config.empty)
        );

        return;
    }

    // Render interactive checklist

    if (section === "checklist") {

        renderChecklist(findings);

        return;
    }

    // Render regular analysis findings

    findings.forEach((finding, index) => {

        const card = createFindingCard(
            finding,
            section,
            index
        );

        elements.findingsList.appendChild(card);

    });
}

/* ========================================
   Dashboard Management
======================================== */

function showDashboard() {

    if (!state.analysis || !state.documentInfo) {
        return;
    }

    elements.documentType.textContent =
        state.analysis.document_type || "Document analysis";

    elements.documentType.lang =
        state.analysis.language || state.language;

    elements.dashboardFilename.textContent =
        state.documentInfo.filename;

    elements.dashboardPageCount.textContent =
        `${state.documentInfo.pageCount} page(s)`;

    elements.dashboardLanguage.textContent =
        state.language === "te"
            ? "Telugu"
            : "English";

    elements.datesCount.textContent =
        getFindings("important_dates").length;

    elements.amountsCount.textContent =
        getFindings("amounts").length;

    elements.obligationsCount.textContent =
        getFindings("obligations").length;

    elements.warningsCount.textContent =
        getFindings("warnings").length;

    renderAnalysisSection("summary");

    elements.landingPage.hidden = true;

    elements.dashboard.hidden = false;

    document.querySelector(".nav-links").hidden = true;

    window.scrollTo(0, 0);

    elements.documentType.focus({
        preventScroll: true
    });
}


function startNewDocument() {

    if (state.isLoading || state.isChatLoading) {
        return;
    }

    const confirmed = window.confirm(
        "Start a new document? Your current analysis " +
        "and progress will be cleared."
    );

    if (!confirmed) {
        return;
    }

    clearSelectedFile();

    elements.findingsList.replaceChildren();

    elements.documentType.textContent =
        "Document analysis";

    elements.dashboardFilename.textContent = "";

    elements.dashboardPageCount.textContent = "";

    elements.dashboardLanguage.textContent = "";

    elements.dashboard.hidden = true;

    elements.landingPage.hidden = false;

    document.querySelector(".nav-links").hidden = false;

    window.scrollTo(0, 0);

    elements.browseButton.focus({
        preventScroll: true
    });
}


function initializeDashboard() {

    elements.workspaceLinks.forEach(link => {

        link.addEventListener("click", () => {

            renderAnalysisSection(
                link.dataset.section
            );

        });

    });

    elements.newDocumentButton.addEventListener(
        "click",
        startNewDocument
    );
}



/* ========================================
   Form Submission
======================================== */


async function handleFormSubmit(event) {

    event.preventDefault();

    if (state.isLoading) {
        return;
    }

    if (!state.selectedFile) {

        showError("Please select a document first.");

        return;
    }

    clearError();
    resetAnalysisState();
    setLoading(true);

    const file = state.selectedFile;
    const language = state.language;

    try {

        // Step 1: Upload and extract document text

        setStatus("Uploading your document...");

        showProcessing(
            "Reading your document",
            "Extracting readable text from your file.",
            0
        );

        const uploadResult = await uploadDocument(file);

        if (
            !Array.isArray(uploadResult.pages) ||
            uploadResult.pages.length === 0
        ) {

            throw new Error(
                "No readable document pages were returned."
            );
        }

        state.pages = uploadResult.pages;

        state.documentInfo = {
            filename: uploadResult.filename || file.name,
            pageCount: uploadResult.page_count
        };


        // Step 2: Analyze extracted document

        setStatus("AI analysis in progress...");

        showProcessing(
            "Analyzing your document",
            "Identifying important information in your selected language.",
            1
        );

        const analysisResult = await analyzeDocument(
            state.pages,
            language
        );

        if (
            !analysisResult.analysis ||
            !Array.isArray(analysisResult.analysis.summary)
        ) {

            throw new Error(
                "The server returned an invalid analysis result."
            );
        }

        state.analysis = analysisResult.analysis;


        // Step 3: Analysis completed

        updateProcessingStep(3);

        const languageName = language === "te"
            ? "Telugu"
            : "English";

        elements.analysisSuccessDetails.textContent =
            `${uploadResult.page_count} page(s) analyzed ` +
            `successfully in ${languageName}.`;

        elements.analysisSuccess.hidden = false;

        setStatus("Your document analysis is ready.");

        console.log("LEXORA: Document analysis completed.");
        showDashboard();

    } catch (error) {

        console.error("LEXORA processing error:", error);

        resetAnalysisState();

        showError(
            error.message || "Unable to process the document."
        );

        setStatus(
            "Processing failed. Please try again."
        );

    } finally {

        hideProcessing();
        setLoading(false);

    }
}



/* ========================================
   Application Initialization
======================================== */

function initializeApp() {

    const checkedLanguage = document.querySelector(
        'input[name="language"]:checked'
    );

    if (checkedLanguage) {
        state.language = checkedLanguage.value;
    }

    elements.browseButton.addEventListener("click", () => {

        elements.fileInput.click();

    });

    elements.fileInput.addEventListener("change", event => {

        const file = event.target.files[0];

        if (file) {
            handleFileSelection(file);
        }

    });

    elements.removeFile.addEventListener("click", () => {

        clearSelectedFile();

        elements.browseButton.focus();

    });

    elements.uploadForm.addEventListener(
        "submit",
        handleFormSubmit
    );

    initializeDragAndDrop();
    initializeLanguageSelection();
    initializeDashboard();
    initializeChat();

    console.log("LEXORA: Frontend initialized successfully.");
}


initializeApp();
