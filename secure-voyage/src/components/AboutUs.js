import React from 'react';
import './AboutUs.css';

const AboutUs = () => {
  const scrollToAbout = (e) => {
    e.preventDefault();
    document.querySelector('#about').scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <>
      <header className="hero">
        <video autoPlay muted loop id="heroVideo">
          <source src="/videos/your-video.mp4" type="video/mp4" />
          Your browser does not support the video tag.
        </video>
        <div className="overlay"></div>
        <div className="hero-content">
          <h1>We Are Secure Voyage</h1>
          <p>Your trusted travel safety guide</p>
          <a href="#about" className="btn" onClick={scrollToAbout}>Join Us</a>
        </div>
      </header>

      <section id="about" className="about">
        <div className="container">
          <h2>Our Mission</h2>
          <p>To provide safe and informed travel experiences around the globe.</p>

          <div className="features">
            <div className="feature">
              <img src={require('./globe.jpg')} alt="Global Safety" />
              <h3>Worldwide Safety</h3>
              <p>Access safety info across countries and cities.</p>
            </div>
            <div className="feature">
              <img src={require('./travelsafety.png')} alt="Secure Travel" />
              <h3>Trusted Travel</h3>
              <p>Get real-time alerts and safety updates.</p>
            </div>
            <div className="feature">
              <img src={require('./globe.jpg')} alt="Traveler Tools" />
              <h3>Traveler Tools</h3>
              <p>Use maps, guides, and custom safety trackers.</p>
            </div>
          </div>
        </div>
      </section>

      <footer>
        <p>© 2025 Secure Voyage. All rights reserved.</p>
        <p>Travel Smart. Travel Safe.</p>
      </footer>
    </>
  );
};

export default AboutUs;
