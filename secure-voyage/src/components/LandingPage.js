import React from 'react';
import { Link } from 'react-router-dom';
import './LandingPage.css';

const LandingPage = () => {
  return (
    <div className="landing-page">
      <header className="hero">
        <h1>Welcome to Secure Voyage</h1>
        <p>Your trusted companion for safe travel decisions</p>
        <Link to="/login" className="cta-button">Get Started</Link>
      </header>
      <section className="features">
        <h2>Why Choose Secure Voyage?</h2>
        <div className="feature-grid">
          <div className="feature-item">
            <h3>Real-time Safety Data</h3>
            <p>Access up-to-date information about location safety</p>
          </div>
          <div className="feature-item">
            <h3>Comprehensive Analysis</h3>
            <p>Get insights on weather, crime rates, and more</p>
          </div>
          <div className="feature-item">
            <h3>Interactive Maps</h3>
            <p>Visualize safety data with Google Maps integration</p>
          </div>
        </div>
      </section>
    </div>
  );
};

export default LandingPage;
