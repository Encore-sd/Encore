
//Send the verification code using Brevo, for the purpose of working in production
const sendVerificationEmail = async (email, verificationCode) => {
	const apiKey = process.env.BREVO_API_KEY;
	const senderEmail = process.env.EMAIL_FROM || 'no-reply@encoremail.westinmathies.com';
	const senderName = process.env.EMAIL_FROM_NAME || 'Encore_Team';

	if (!apiKey) {
		throw new Error('BREVO_API_KEY is not set');
	}

	const response = await fetch('https://api.brevo.com/v3/smtp/email', {
		method: 'POST',
		headers: {
			'accept': 'application/json',
			'api-key': apiKey,
			'content-type': 'application/json'
		},
		body: JSON.stringify({
			sender: { name: senderName, email: senderEmail },
			to: [{ email }],
			subject: 'Verify Your Encore Account',
			textContent: `Your verification code is: ${verificationCode}`,
			htmlContent: `<h3>Welcome to Encore!</h3><p>Your verification code is: <b>${verificationCode}</b></p>`
		})
	});

	if (!response.ok) {
		const errorBody = await response.text();
		throw new Error(`Brevo API error (${response.status}): ${errorBody}`);
	}

	return true;
};

module.exports = { sendVerificationEmail };

/*
//This works for SMTP requests, this was for local set-up and testing, the Brevo api above is now used
const nodemailer = require('nodemailer');

//configure transporter using environment variables
const transporter = nodemailer.createTransport({
	host: process.env.EMAIL_HOST || 'smtp.mailtrap.io',
	port: process.env.EMAIL_PORT || 2525,
	auth: {
		user: process.env.EMAIL_USER || '',
		pass: process.env.EMAIL_PASSWORD || ''
	}
});

//Sends a 6 digit verification code email to the user
//@param {string} email - Recipient email address
//@param {string} verificationCode - 6 digit verification code string
const sendVerificationEmail = async (email, verificationCode) => {
	try {
		await transporter.sendMail({
			from: '"Encore Support" <no-reply@encore-rewind.com>',
			to: email,
			subject: "Verify Your Encore Account",
			text: `Your verification code is: ${verificationCode}`,
			html: `<h3>Welcome to Encore!</h3><p>Your verification code is: <b>${verificationCode}</b></p>`
		});
		return true;
	} catch (error){
		throw error;
	}
};

module.exports = {
	sendVerificationEmail
}
*/
