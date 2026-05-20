<template>
  <footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-grid">
        <div class="contact-section">
          <h2 class="footer-title">Get in <span class="highlight">Touch</span></h2>
          <p class="footer-desc">Discuss your project requirements with our technical team.</p>

          <form class="contact-form" @submit.prevent="handleSubmit">
            <div class="form-row">
              <div class="form-group">
                <label>NAME</label>
                <input type="text" placeholder="John Doe" />
              </div>
              <div class="form-group">
                <label>EMAIL</label>
                <input type="email" placeholder="john@example.com" />
              </div>
            </div>

            <div class="form-group">
              <label>COMPANY</label>
              <input type="text" placeholder="Company Name Ltd." />
            </div>

            <div class="form-group">
              <label>MESSAGE</label>
              <textarea rows="4" placeholder="How can we help you?"></textarea>
            </div>

            <button type="submit" class="btn-submit">Submit Request</button>
          </form>
        </div>

        <div class="links-section">
          <div class="links-grid">
            <div class="link-col">
              <h4>Product</h4>
              <ul>
                <li><a href="#">Hardware Solutions</a></li>
                <li><a href="#">Software Suite</a></li>
                <li><a href="#">Cloud Platform</a></li>
                <li><a href="#">Edge Computing</a></li>
              </ul>
            </div>
            <div class="link-col">
              <h4>Company</h4>
              <ul>
                <li><a href="#">About Us</a></li>
                <li><a href="#">Careers</a></li>
                <li><a href="#">Newsroom</a></li>
                <li><a href="#">Contact</a></li>
              </ul>
            </div>
          </div>

          <div class="social-block">
            <h4>Connect</h4>
            <div class="social-icons">
              <a href="#" class="social-icon">Test1</a>
              <a href="#" class="social-icon">Test2</a>
              <a href="#" class="social-icon">Test3</a>
              <a href="#" class="social-icon">Test4</a>
            </div>
          </div>
        </div>
      </div>

      <div class="footer-bottom">
        <p>&copy; 2026 FastUMI Pro. All rights reserved.</p>
        <div class="footer-legal">
          <a href="#">Privacy Policy</a>
          <a href="#">Terms of Service</a>
          <a href="#">Cookie Settings</a>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup lang="ts">
  const handleSubmit = () => {
    alert('Form submitted (Demo)')
  }
</script>

<style scoped>
  .site-footer {
    background-color: #111;
    color: white;
    padding-top: 6rem;
    padding-bottom: 3rem;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    width: 100%;
    position: relative;
    z-index: 10;
  }

  .footer-inner {
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 1.5rem;
  }

  .footer-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 4rem;
  }

  @media (min-width: 1024px) {
    .footer-grid {
      grid-template-columns: 1fr 1fr;
    }
  }

  .footer-title {
    font-size: 1.875rem;
    font-weight: 700;
    margin-bottom: 1.5rem;
  }

  .highlight {
    color: #86c022;
  }

  .footer-desc {
    color: #9ca3af;
    margin-bottom: 2rem;
  }

  .contact-form {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }
  .form-row {
    display: grid;
    grid-template-columns: 1fr;
    gap: 1rem;
  }
  @media (min-width: 640px) {
    .form-row {
      grid-template-columns: 1fr 1fr;
    }
  }

  .form-group label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #6b7280;
    text-transform: uppercase;
    display: block;
    margin-bottom: 0.25rem;
  }

  .form-group input,
  .form-group textarea {
    width: 100%;
    background-color: #1b1b1b;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 0.25rem;
    padding: 0.75rem;
    color: white;
    outline: none;
    transition: border-color 0.2s;
  }

  .form-group input:focus,
  .form-group textarea:focus {
    border-color: #86c022;
  }

  .btn-submit {
    background-color: #86c022;
    color: black;
    padding: 0.75rem 1.5rem;
    border-radius: 0.25rem;
    font-weight: 500;
    border: none;
    cursor: pointer;
    width: fit-content;
  }

  .btn-submit:hover {
    background-color: #e5e7eb;
  }

  /* 链接区域 */
  .links-section {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .links-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
  }

  .link-col h4,
  .social-block h4 {
    font-size: 1.125rem;
    font-weight: 700;
    margin-bottom: 1rem;
  }

  .link-col ul {
    list-style: none;
    padding: 0;
    margin: 0;
  }
  .link-col li {
    margin-bottom: 0.5rem;
  }
  .link-col a {
    color: #9ca3af;
    text-decoration: none;
    transition: color 0.2s;
  }
  .link-col a:hover {
    color: #86c022;
  }

  .social-block {
    margin-top: 3rem;
  }
  .social-icons {
    display: flex;
    gap: 1rem;
  }
  .social-icon {
    width: 2.5rem;
    height: 2.5rem;
    background-color: #252525;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #9ca3af;
    text-decoration: none;
    transition: all 0.2s;
  }
  .social-icon:hover {
    background-color: #86c022;
    color: black;
  }

  /* 底部版权 */
  .footer-bottom {
    margin-top: 4rem;
    padding-top: 2rem;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
    color: #4b5563;
    font-size: 0.75rem;
  }

  @media (min-width: 768px) {
    .footer-bottom {
      flex-direction: row;
      justify-content: space-between;
    }
  }

  .footer-legal {
    display: flex;
    gap: 1.5rem;
  }
  .footer-legal a {
    color: #4b5563;
    text-decoration: none;
  }
  .footer-legal a:hover {
    color: #9ca3af;
  }
</style>
