
const API_URL = "http://127.0.0.1:8000";

const uploadButton = document.getElementById("uploadButton");
const askButton = document.getElementById("askButton");


// PDF Upload
uploadButton.addEventListener("click", async function () {

    const fileInput = document.getElementById("pdfFile");
    const status = document.getElementById("uploadStatus");

    if (fileInput.files.length === 0) {
        status.textContent = "Please select a PDF file first.";
        return;
    }

    const file = fileInput.files[0];

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        status.textContent = "Only PDF files are allowed.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadButton.disabled = true;
    uploadButton.textContent = "Uploading...";
    status.textContent = "Processing your PDF. Please wait...";

    try {

        const response = await fetch(`${API_URL}/upload-pdf`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        status.textContent =
            data.message + " Total chunks: " + data.total_chunks;
        await loadDocuments();

    } catch (error) {

        status.textContent = "Error: " + error.message;

    } finally {

        uploadButton.disabled = false;
        uploadButton.textContent = "Upload PDF";

    }

});


// Ask AI
askButton.addEventListener("click", async function () {

    const question = document.getElementById("questionInput").value.trim();

    const answerBox = document.getElementById("answer");
    const sourcesBox = document.getElementById("sources");

    if (!question) {
        answerBox.textContent = "Please enter a question.";
        return;
    }

    askButton.disabled = true;
    askButton.textContent = "Generating...";
    answerBox.textContent = "Searching documents and generating answer...";
    sourcesBox.textContent = "Retrieving source references...";

    try {

        const response = await fetch(`${API_URL}/ask`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Question request failed.");
        }

        // Clean Markdown symbols from the AI response
let cleanAnswer = data.answer;

cleanAnswer = cleanAnswer
    .replace(/\\?\*\*/g, "")
    .replace(/^#{1,6}\s*/gm, "")
    .replace(/^\s*[-*]\s+/gm, "• ")
    .replace(/\\`/g, "");

answerBox.textContent = cleanAnswer;

        sourcesBox.innerHTML = "";

        if (!data.sources || data.sources.length === 0) {

            sourcesBox.textContent = "No source references found.";

        } else {

            data.sources.forEach(source => {

                const sourceItem = document.createElement("p");

                sourceItem.textContent =
                    "Document: " + source.filename +
                    " | Page: " + source.page;

                sourcesBox.appendChild(sourceItem);

            });

        }

    } catch (error) {

        answerBox.textContent = "Error: " + error.message;
        sourcesBox.textContent = "";

    } finally {

        askButton.disabled = false;
        askButton.textContent = "Generate Answer";

    }

});


const uploadArea = document.getElementById("uploadArea");
const pdfFile = document.getElementById("pdfFile");
const fileName = document.getElementById("fileName");

pdfFile.addEventListener("change", function () {

    if (pdfFile.files.length > 0) {
        fileName.textContent = pdfFile.files[0].name;
    } else {
        fileName.textContent = "No document selected";
    }

});

uploadArea.addEventListener("dragover", function (event) {
    event.preventDefault();
    uploadArea.classList.add("drag-over");
});

uploadArea.addEventListener("dragleave", function () {
    uploadArea.classList.remove("drag-over");
});

uploadArea.addEventListener("drop", function (event) {

    event.preventDefault();

    uploadArea.classList.remove("drag-over");

    const files = event.dataTransfer.files;

    if (files.length > 0) {

        if (!files[0].name.toLowerCase().endsWith(".pdf")) {
            fileName.textContent = "Please select a PDF file.";
            return;
        }

        const transfer = new DataTransfer();
        transfer.items.add(files[0]);

        pdfFile.files = transfer.files;
        fileName.textContent = files[0].name;

    }

});

// Load uploaded documents
async function loadDocuments() {

    const documentsList = document.getElementById("documentsList");

    documentsList.textContent = "Loading documents...";

    try {

        const response = await fetch(`${API_URL}/documents`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not load documents.");
        }

        documentsList.innerHTML = "";

        if (data.documents.length === 0) {

            documentsList.textContent = "No documents uploaded yet.";
            return;

        }

       
    
data.documents.forEach(doc => {

    const documentItem = document.createElement("div");

    documentItem.className = "document-item";

    const title = document.createElement("h4");
    title.textContent = doc.original_filename;

    const chunks = document.createElement("p");
    chunks.textContent = "Chunks: " + doc.total_chunks;

    const uploaded = document.createElement("p");
    uploaded.textContent =
        "Uploaded: " +
        new Date(doc.uploaded_at).toLocaleString();

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete Document";

    deleteButton.addEventListener("click", function () {
        deleteDocument(doc.document_id);
    });

    documentItem.appendChild(title);
    documentItem.appendChild(chunks);
    documentItem.appendChild(uploaded);
    documentItem.appendChild(deleteButton);

    documentsList.appendChild(documentItem);

});

    } catch (error) {

        documentsList.textContent = "Error: " + error.message;

    }

}


// Refresh documents button
document.getElementById("refreshDocumentsButton")
    .addEventListener("click", loadDocuments);


// Load documents when page opens
loadDocuments();

async function deleteDocument(documentId) {

    const confirmDelete = confirm(
        "Are you sure you want to delete this document?"
    );

    if (!confirmDelete) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/documents/${documentId}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Document deletion failed.");
        }

        alert("Document deleted successfully!");

        await loadDocuments();

    } catch (error) {

        alert("Error: " + error.message);

    }

}
