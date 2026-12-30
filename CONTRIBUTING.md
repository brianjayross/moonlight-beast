# Contributing to Moonlight Beast

Thank you for your interest in contributing to the Moonlight Beast project! We welcome contributions from community members in various forms.

## Types of Contributions

We appreciate contributions in the following areas:

### 🐛 Bug Reports
Found an issue? Please report it by creating an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs. actual behavior
- Screenshots or logs if applicable

### ✨ Feature Requests
Have an idea? Share it by:
- Describing the feature and its benefits
- Explaining the use case
- Providing examples if possible

### 📚 Documentation
Help improve our documentation:
- Fix typos or clarify explanations
- Add examples or use cases
- Translate documentation
- Improve code comments

### 💻 Code Contributions
Ready to code? Follow these steps:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes** - Follow code style guidelines
4. **Test your changes**:
   ```bash
   PYTHONPATH=scripts python -m unittest discover -s tests -v
   python scripts/validate_metadata.py --metadata-dir metadata --max-supply 9999
   ```
5. **Commit and push**: `git push origin feature/your-feature-name`
6. **Create a Pull Request** with a clear description

## Code Style Guidelines

- Use 2-space indentation
- Use camelCase for variables and functions
- Write descriptive variable names
- Add comments for complex logic

## Need Help?

- 📖 Read the [documentation](./docs/)
- 💬 Join our [Discord](https://discord.gg/)
- 📧 Email us at contact@example.com

Thank you for helping make Moonlight Beast better! 🌙✨