// Name of file: script_community.js

const communityLists = [
    { name: "Verbes", author: "Eva", views: 18200, likes: 399, image: "https://www.jobe-truffer.ch/wp-content/uploads/2025/03/Couverture-Verbes.jpg" },
    { name: "Fruits", author: "Léo", views: 15800, likes: 323, image: "https://img.freepik.com/photos-gratuite/fruits-colores-delicieux-frais-murs-juteux-bureau-blanc_179666-169.jpg" },
    { name: "Couleurs", author: "Marie", views: 12300, likes: 281, image: "https://www.adobe.com/fr/creativecloud/design/discover/media_18dcf6efa482a89c8aa599594120a83561568f3b8.jpg?width=750&format=jpg&optimize=medium" },
    { name: "Animaux", author: "Ali", views: 10900, likes: 211, image: "https://i.guim.co.uk/img/static/sys-images/Guardian/Pix/pictures/2013/9/12/1378996016011/A-male-Proboscis-monkey-N-002.jpg?width=700&quality=85&auto=format&fit=max&s=07b227b4bffb780434b7c93ff4814a98" },
    { name: "Adjectifs", author: "Noah", views: 9400, likes: 178, image: "https://www.lepointdufle.net/ia/adjectifs1.jpg" },
    { name: "Objets", author: "Sophia", views: 8800, likes: 155, image: "https://media.istockphoto.com/id/500928698/fr/photo/salissure-commode.jpg?s=612x612&w=0&k=20&c=XjcuVC5qMBTFBhI8VuDFoZZh05nymu5nI0dIE9k1jMQ=" },
    { name: "Pays", author: "Emma", views: 7600, likes: 130, image: "https://media.istockphoto.com/id/1329836000/photo/signpost-with-national-flags-of-different-countries.jpg?s=612x612&w=0&k=20&c=hbT4Z0L-8Ewx5g3evHGQVivbSB-QnDCpPASo6iZdadw=" },
    { name: "Météo", author: "Lucas", views: 6800, likes: 104, image: "https://via.placeholder.com/400x280?text=Météo" },
    { name: "Sports", author: "Clara", views: 15000, likes: 290, image: "https://sportforlife.ca/wp-content/uploads/2016/06/ltad-athletics.jpg" },
    { name: "Maison", author: "Nina", views: 13500, likes: 240, image: "https://fr.web.img5.acsta.net/pictures/16/10/14/15/33/486240.jpg" },
    { name: "Émotions", author: "Tom", views: 12500, likes: 214, image: "https://via.placeholder.com/400x280?text=Émotions" },
    { name: "Vêtements", author: "Amira", views: 11200, likes: 200, image: "https://via.placeholder.com/400x280?text=Vêtements" },
    { name: "Transport", author: "Zoe", views: 10000, likes: 188, image: "https://via.placeholder.com/400x280?text=Transport" },
    { name: "École", author: "Jules", views: 9400, likes: 175, image: "https://via.placeholder.com/400x280?text=École" },
    { name: "Technologie", author: "Aya", views: 9100, likes: 169, image: "https://via.placeholder.com/400x280?text=Technologie" },
    { name: "Famille", author: "Olivier", views: 8800, likes: 162, image: "https://via.placeholder.com/400x280?text=Famille" }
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
    message.style.transform = "translateX(-50%)"; // Center horizontally
    message.style.backgroundColor = "rgb(87, 183, 128)"; // Soft green-blue
    message.style.color = "white";
    message.style.padding = "20px 36px"; // Bigger padding
    message.style.borderRadius = "12px";
    message.style.boxShadow = "0 6px 16px rgba(0, 0, 0, 0.2)";
    message.style.fontFamily = "'Poppins', sans-serif";
    message.style.fontSize = "1.3rem"; // Bigger text
    message.style.zIndex = "9999";
    message.style.transition = "opacity 0.5s ease";
    message.style.opacity = "0"; // Start invisible
    document.body.appendChild(message);
}

message.textContent = `List "${listType}" published!`;
message.style.display = "block";

// Trigger fade-in
setTimeout(() => {
    message.style.opacity = "1";
}, 10);

// Fade-out after 3 seconds
setTimeout(() => {
    message.style.opacity = "0";

    // Fully hide after fade-out
    setTimeout(() => {
        message.style.display = "none";
    }, 500); // Match the transition time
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
    <button class="copy-button">Copy Info</button>
`;

        grid.appendChild(card);
    });
};