/// The public live demo, built with `--dart-define=DEMO=true`: the sign-in screen offers the
/// seeded accounts in one tap. Their password is public, and the data resets every day.
class DemoConfig {
  DemoConfig._();

  static const enabled = bool.fromEnvironment('DEMO');

  static const password = 'password123';
  static const customer = 'customer@khojlo.app';
  static const owner = 'owner@khojlo.app';
}
