/* Script for translations.  It uses WebSocket communication to synchronize language settings in real-time */
var translations = {
    "english": {
        "welcome": "Welcome",
        "edit": "Edit profile",
        "update": "Update profile",
        "username": "Username",
        "picture": "Profile picture",
        "save": "Save",
        "close": "Close",
        "language": "Language",
        "author": "Authors",
        "game": "Game",
        "play": "Play a:",
        "match": "Match",
        "tournament": "Tournament",
        "won": "Win(s)",
        "lost": "Defeat(s)",
        "tourn": "Tournament(s) won",
        "1v1": "Play a 1v1 match:",
        "online": "Online",
        "users": "Users",
        "profile": "profile",
        "pending": "pending",
        "add": "add friend",
        "playpong": "Pong",
        "account": "No account yet?",
        "signin": "Sign in",
        "here": "Sign up here",
        "or": "or",
        "42login": "Log in with",
        "signup": "Sign up",
        "email": "Email adress",
        "password": "Password",
        "submit": "Submit",
        "logout": "Log out",
        "localmatch": "Local match",
        "opponent": "Choose an alias for your opponent",
        "start": "Start",
        "onlinematch": "Online match",
        "localtourn": "Local tournament",
        "onlinetourn": "Online tournament",
    },
    "français": {
        "welcome": "Bienvenue",
        "edit": "Modifier profil",
        "update": "Mise à jour du profil",
        "username": "Nom d'utilisateur",
        "picture": "Photo de profil",
        "save": "Enregistrer",
        "close": "Fermer",
        "language": "Langue",
        "author": "Auteurs",
        "game": "Jeu",
        "play": "Démarrer un :",
        "match": "Match",
        "tournament": "Tournoi",
        "won": "Victoire(s)",
        "lost": "Défaite(s)",
        "tourn": "Tournoi(s) gagné(s)",
        "1v1": "Jouer un match 1v1 :",
        "online": "En ligne",
        "users": "Utilisateurs",
        "profile": "profil",
        "pending": "attente",
        "add": "ajouter",
        "playpong": "Pong",
        "account": "Pas de compte?",
        "signin": "Se connecter",
        "here": "Inscris-toi ici.",
        "or": "ou",
        "42login": "Se connecter avec",
        "signup": "S'enregistrer",
        "email": "Adresse email",
        "password": "Mot de passe",
        "submit": "Confirmer",
        "logout": "Se déconnecter",
        "localmatch": "Partie en local",
        "opponent": "Choisis un alias pour ton adversaire",
        "start": "Démarrer",
        "onlinematch": "Partie en ligne",
        "localtourn": "Tournoi en local",
        "onlinetourn": "Tournoi en ligne",
    },
    "portugues": {
        "welcome": "Bem Vindo",
        "edit": "Editar perfil",
        "update": "Atualizacao do perfil",
        "username": "Nome de usuario",
        "picture": "Foto de perfil",
        "save": "Savar",
        "close": "Fechar",
        "language": "Idioma",
        "author": "Autores",
        "game": "Jogo",
        "play": "Iniciar uma :",
        "match": "Partida",
        "tournament": "Torneio",
        "won": "Vitoria(s)",
        "lost": "Derrota(s)",
        "tourn": "Torneio(s) ganhado(s)",
        "1v1": "Jogar uma partida 1v1 :",
        "online": "Online",
        "users": "Usuarios",
        "profile": "perfil",
        "pending": "pendente",
        "add": "adicionar",
        "playpong": "Pong",
        "account": "Sem conta?",
        "signin": "Iniciar sessao",
        "here": "Registrar-se aqui.",
        "or": "ou",
        "42login": "Iniciar sessao com",
        "signup": "Registrar",
        "email": "e-mail",
        "password": "senha",
        "submit": "Confirmar",
        "logout": "fechar sessao",
        "localmatch": "Partida local",
        "opponent": "Esclha um nome para o seu oponente",
        "start": "Iniciar",
        "onlinematch": "Partida online",
        "localtourn": "Torneio local",
        "onlinetourn": "Torneio onine",
    }
};


function applyTranslation(language) {
    // Check if a language was provided
    if (!language) {
        // If no language is provided, find the currently active language button
        var activeLanguage = document.querySelector('.chooseLanguage.active');
        // Get the text content of the active button and convert it to lowercase
        var language = this.textContent.trim().toLowerCase();
    }
    // Select all elements that need to be translated (elements with data-translate attribute)
    var elements = document.querySelectorAll('[data-translate]');
    // Iterate over each element that needs translation
    elements.forEach(function(element) {
        // Get the translation for the current element based on the selected language
        var translation = translations[language][element.getAttribute('data-translate')];
        
        // If a translation is found for the element
        if (translation) {
            // If the element has text content, update it with the translation
            if (element.textContent)
                element.textContent = translation;
            // If the element has a placeholder attribute, update it with the translation
            else if (element.placeholder) {
                element.placeholder = translation;
            }
            // If the element has a title attribute, update it with the translation
            else if (element.title) {
                element.title = translation;
            }
        }
        // Log to the console that the translation has been applied
        console.log("traslation applied applied");
    });
    // Find the currently active language button
    var activeLanguage = document.querySelector('.chooseLanguage.active');
    // If an active language button is found, remove the 'active' class
    if (activeLanguage) {
        activeLanguage.classList.remove('active');
    }
    // Find the new language button based on the provided language
    var newLanguage = document.getElementById(language);
    // If the new language button exists, add the 'active' class to it
    if (newLanguage) {
        newLanguage.classList.add('active');
    }
}

/* This function manages WebSocket communication to synchronize 
** language changes in real-time between users or sessions 
*/
function runSocketLanguage() {
    /*1. Creates a WebSocket connection to the server, allowing communication for language updates */
    let url = `wss://${window.location.host}/ws/language/`
    const languageSock = new WebSocket(url);
    
    /*2.  Attaches event listener to each language button */
    var buttons = document.querySelectorAll('.chooseLanguage'); // selects all HTML elements that have the class .chooseLanguage (clickable buttons)
    // Attaches an event listener for each button that listens for a "click" event
    buttons.forEach(function(button) {
    button.addEventListener('click', function() {
        var language = this.textContent.trim().toLowerCase(); // extracts the text content of the clicked button in the correct format 
        applyTranslation(language); // immediately updates the page with the correct language after translation
        var message = {
            action: 'set_language',
            language: language
        };
        languageSock.send(JSON.stringify(message)); // this tells the server that the user has changed the language setting
        });
    });
    /* 3. Handling WebSocket Events 
    ** Setting up a listener that runs a specific set of instructions when the WebSocket connection to the server is successfully opened.
    ** ie "once I can talk to the server, do the following."
    ** Inside this function, request to the server is being sent to get the current language setting as soon as the connection is ready.
    ** It ensures that you only attempt to communicate with the server after the connection has been established and prevents errors.
    */

    languageSock.onopen = function() {
        var message = {
            action: 'get_language'
        };
        languageSock.send(JSON.stringify(message));
    };
    /* 
    ** "whenever I get a message from the server, do the following..."
    ** --> check if its the language, if yes retrieve the language property from the message object.
    ** Update the webpage to reflect the selected language
    */
    languageSock.onmessage = function(event) {
        var message = JSON.parse(event.data);
        if (message.action === 'get_language') {
            var language = message.language;
            applyTranslation(language);
        }
    };

}
/*
** Function is called to execute all the logic defined above. 
** This sets everything in motion when the script is loaded.
*/
runSocketLanguage();


/* wss:// is the WebSocket Secure protocol (similar to HTTPS, but for WebSocket), ensuring encrypted communication 
** window.location.host dynamically fetches the current host URL (domain + port), ensuring that the WebSocket connection points to the right server.
** /ws/language/ is the specific WebSocket endpoint on the server designed to handle language settings.
** The new WebSocket(url) initializes a WebSocket object (languageSock), which will manage the connection.
*/