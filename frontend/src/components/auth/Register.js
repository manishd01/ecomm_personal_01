import React, { useState } from "react";
import { authAPI } from "../../services/api";

function Register({ onClose, onLogin }) {
  const [formData, setFormData] = useState({
    first_name: "",
    last_name: "",
    email: "",
    password: "",
    confirmPassword: "",

    // Optional fields
    phone: "",
    address: "",
    city: "",
    state: "",
    postal_code: "",
    country: "",
  });

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setSuccess("");

    if (formData.password !== formData.confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      const response = await authAPI.register({
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email,
        password: formData.password,

        phone: formData.phone || null,
        address: formData.address || null,
        city: formData.city || null,
        state: formData.state || null,
        postal_code: formData.postal_code || null,
        country: formData.country || null,
      });

      if (!response.success) {
        setError(response.error);
        return;
      }

      setSuccess("Account created successfully. Please login.");

      setTimeout(() => {
        onLogin();
      }, 1000);
    } catch (error) {
      setError("Registration failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-overlay" onMouseDown={onClose}>
      <div
        className="auth-modal register-modal"
        onMouseDown={(event) => event.stopPropagation()}
      >
        {/* =========================
            MODAL HEADER
        ========================= */}

        <div className="auth-modal-header">
          <div className="auth-header">
            <div className="auth-icon">🛒</div>

            <h2>Create Account</h2>

            <p>Create your account and start shopping.</p>
          </div>

          <button type="button" className="modal-close" onClick={onClose}>
            ×
          </button>
        </div>

        {/* =========================
            SCROLLABLE CONTENT
        ========================= */}

        <div className="register-scroll-area">
          {error && <div className="auth-error">{error}</div>}

          {success && <div className="auth-success">{success}</div>}

          <form onSubmit={handleSubmit}>
            {/* =========================
                REQUIRED DETAILS
            ========================= */}

            <div className="form-section">
              <div className="section-heading">Account Details</div>

              <div className="form-row">
                <div className="form-group">
                  <label>
                    First Name <span className="required">*</span>
                  </label>

                  <input
                    type="text"
                    name="first_name"
                    placeholder="First name"
                    value={formData.first_name}
                    onChange={handleChange}
                    required
                    maxLength={100}
                  />
                </div>

                <div className="form-group">
                  <label>
                    Last Name <span className="required">*</span>
                  </label>

                  <input
                    type="text"
                    name="last_name"
                    placeholder="Last name"
                    value={formData.last_name}
                    onChange={handleChange}
                    required
                    maxLength={100}
                  />
                </div>
              </div>

              <div className="form-group">
                <label>
                  Email <span className="required">*</span>
                </label>

                <input
                  type="email"
                  name="email"
                  placeholder="Enter your email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>
                    Password <span className="required">*</span>
                  </label>

                  <input
                    type="password"
                    name="password"
                    placeholder="Create password"
                    value={formData.password}
                    onChange={handleChange}
                    required
                    minLength={8}
                    maxLength={128}
                  />
                </div>

                <div className="form-group">
                  <label>
                    Confirm Password <span className="required">*</span>
                  </label>

                  <input
                    type="password"
                    name="confirmPassword"
                    placeholder="Confirm password"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    required
                  />
                </div>
              </div>
            </div>

            {/* =========================
                OPTIONAL DETAILS
            ========================= */}

            <div className="form-section optional-section">
              <div className="optional-title">
                <div>
                  <div className="section-heading">Additional Details</div>

                  <p>
                    You can add these details now or later from your profile.
                  </p>
                </div>

                <span>Optional</span>
              </div>

              {/* Phone */}

              <div className="form-group">
                <label>Phone</label>

                <input
                  type="tel"
                  name="phone"
                  placeholder="Enter phone number"
                  value={formData.phone}
                  onChange={handleChange}
                  maxLength={20}
                />
              </div>

              {/* Address */}

              <div className="form-group">
                <label>Address</label>

                <input
                  type="text"
                  name="address"
                  placeholder="Enter your address"
                  value={formData.address}
                  onChange={handleChange}
                  maxLength={255}
                />
              </div>

              {/* City + State */}

              <div className="form-row">
                <div className="form-group">
                  <label>City</label>

                  <input
                    type="text"
                    name="city"
                    placeholder="City"
                    value={formData.city}
                    onChange={handleChange}
                    maxLength={100}
                  />
                </div>

                <div className="form-group">
                  <label>State</label>

                  <input
                    type="text"
                    name="state"
                    placeholder="State"
                    value={formData.state}
                    onChange={handleChange}
                    maxLength={100}
                  />
                </div>
              </div>

              {/* Postal Code + Country */}

              <div className="form-row">
                <div className="form-group">
                  <label>Postal Code</label>

                  <input
                    type="text"
                    name="postal_code"
                    placeholder="Postal code"
                    value={formData.postal_code}
                    onChange={handleChange}
                    maxLength={20}
                  />
                </div>

                <div className="form-group">
                  <label>Country</label>

                  <input
                    type="text"
                    name="country"
                    placeholder="Country"
                    value={formData.country}
                    onChange={handleChange}
                    maxLength={100}
                  />
                </div>
              </div>
            </div>

            {/* =========================
                SUBMIT
            ========================= */}

            <button type="submit" className="auth-submit" disabled={loading}>
              {loading ? "Creating Account..." : "Create Account"}
            </button>
          </form>
        </div>

        {/* =========================
            MODAL FOOTER
        ========================= */}

        <div className="auth-modal-footer">
          <div className="auth-switch">
            Already have an account?
            <button type="button" onClick={onLogin}>
              Login
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Register;
