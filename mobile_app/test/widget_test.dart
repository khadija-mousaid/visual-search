import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/main.dart';

void main() {
  testWidgets('shows the image button', (tester) async {
    await tester.pumpWidget(const MyApp());
    expect(find.text('Choisir une image'), findsOneWidget);
  });
}
