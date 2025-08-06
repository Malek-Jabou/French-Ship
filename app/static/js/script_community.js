// Name of file: script_community.js


const communityLists = [
  { id_liste: "1", name: "Verbes", author: "Eva", views: 18200, likes: 399, image: "https://www.jobe-truffer.ch/wp-content/uploads/2025/03/Couverture-Verbes.jpg" },
  { id_liste: "2", name: "Fruits", author: "Léo", views: 15800, likes: 323, image: "https://img.freepik.com/photos-gratuite/fruits-colores-delicieux-frais-murs-juteux-bureau-blanc_179666-169.jpg"},
  { id_liste: "3", name: "Couleurs", author: "Marie", views: 12300, likes: 281, image: "https://www.adobe.com/fr/creativecloud/design/discover/media_18dcf6efa482a89c8aa599594120a83561568f3b8.jpg?width=750&format=jpg&optimize=medium"  },
];




function openModal() {
    document.getElementById("modal").classList.remove("hidden");
}

function closeModal() {
    document.getElementById("modal").classList.add("hidden");
}

function addList() {
    const listType = document.getElementById("lists").value.trim();

     if (!listType) {
        validationMessage.style.display = "block";  
        return;
    }
    validationMessage.style.display = "none";

    closeModal();

let message = document.getElementById("publishMessage");
if (!message) {
    message = document.createElement("div");
    message.id = "publishMessage";
    message.style.position = "fixed";
    message.style.left = "50%";
    message.style.bottom = "40px";
    message.style.transform = "translateX(-50%)"; 
    message.style.backgroundColor = "rgb(87, 183, 128)"; 
    message.style.color = "white";
    message.style.padding = "20px 36px"; 
    message.style.borderRadius = "12px";
    message.style.boxShadow = "0 6px 16px rgba(0, 0, 0, 0.2)";
    message.style.fontFamily = "'Poppins', sans-serif";
    message.style.fontSize = "1.3rem"; 
    message.style.zIndex = "9999";
    message.style.transition = "opacity 0.5s ease";
    message.style.opacity = "0"; 
    document.body.appendChild(message);
}

message.textContent = `List "${listType}" published!`;
message.style.display = "block";


setTimeout(() => {
    message.style.opacity = "1";
}, 10);

setTimeout(() => {
    message.style.opacity = "0";

   
    setTimeout(() => {
        message.style.display = "none";
    }, 500); 
}, 3000);
}


communityLists.sort((a, b) => (b.likes + b.views) - (a.likes + a.views));

window.onload = function () {
    const grid = document.getElementById("grid");
    grid.innerHTML = "";

    communityLists.forEach(list => {
        const card = document.createElement("div");
        card.className = "card";

        card.innerHTML = `
            <img src="${list.image}" alt="${list.name}" class="card-image">
            <div class="card-title">${list.name}</div>
            <div class="card-footer">
                <span class="author">Made by: ${list.author}</span>
                <div class="stats">
                    <span class="views">&#128065; ${(list.views / 1000).toFixed(1)}k</span>
                    <span class="likes">&#10084;&#65039; ${list.likes}</span>
                </div>
            </div>
        `;

        card.addEventListener("click", () => openCopyModal(list));

        grid.appendChild(card);
    });
};


let listToCopy = null;

function openCopyModal(list) {
    listToCopy = list;
    document.getElementById("copyListName").textContent = `${list.name} (copy)`;
    document.getElementById("copyError").style.display = "none";
    document.getElementById("copyModal").classList.remove("hidden");
}



function closeCopyModal() {
    document.getElementById("copyModal").classList.add("hidden");
    listToCopy = null;
}
function submitCopy() {
    const error = document.getElementById("copyError");
    const listName = document.getElementById("copyListName").textContent;

    if (!listName) {
        error.textContent = "List name is missing.";
        error.style.display = "block";
        return;
    }

    fetch("/api/list/copy", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            id_liste: listToCopy.id_liste,
            title: listName  
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.valide) {
            closeCopyModal();
            showCopyMessage(`"${listName}" copied successfully!`); 
        } else {
            error.textContent = data.message;
            error.style.display = "block";
        }
    })
    .catch(err => {
        error.textContent = "An error occurred while copying the list.";
        error.style.display = "block";
        console.error(err);
    });
}
