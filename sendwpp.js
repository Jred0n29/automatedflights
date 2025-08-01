const { Client, LocalAuth } = require('whatsapp-web.js');
const fs = require('fs');

const client = new Client({
    authStrategy: new LocalAuth()
});

client.on('qr', (qr) => {
    const qrcode = require('qrcode-terminal');
    qrcode.generate(qr, { small: true });
});

client.on('ready', () => {
    console.log('WhatsApp is ready!');

    const path = './vuelos.txt';
    if (fs.existsSync(path)) {
        const content = fs.readFileSync(path, 'utf8').trim();

        if (content) {
            const number = "573044212747@c.us"; // Reemplaza con tu número

            client.sendMessage(number, content)
                .then(() => {
                    console.log("✅ Mensaje enviado por WhatsApp");

                    // Borrar el contenido del archivo
                    fs.writeFileSync(path, '');
                    console.log("🧹 Contenido de vuelos.txt eliminado");
                })
                .catch(err => {
                    console.error("❌ Error al enviar el mensaje:", err);
                });
        } else {
            console.log("ℹ️ vuelos.txt está vacío, no se envía mensaje.");
        }
    } else {
        console.log("⚠️ El archivo vuelos.txt no existe.");
    }

    // El bot queda activo pero sin hacer nada
    console.log("🤖 Bot listo y en espera (sesión mantenida, pero sin enviar más mensajes).");
});

client.initialize();
