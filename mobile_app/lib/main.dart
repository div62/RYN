import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

const black = Color(0xFF0B0B0C);
const panel = Color(0xFF1A1A1C);
const cream = Color(0xFFD9CCC2);
const grey = Color(0xFF8C8784);

void main() => runApp(const RynApp());

class RynApp extends StatelessWidget {
  const RynApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'RYN',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        scaffoldBackgroundColor: black,
        colorScheme: const ColorScheme.dark(primary: cream, surface: panel),
      ),
      home: const HomeScreen(),
    );
  }
}

class StarLogo extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    final ring = Paint()
      ..color = cream
      ..style = PaintingStyle.stroke
      ..strokeWidth = w * 0.015;
    canvas.save();
    canvas.translate(w / 2, h / 2);
    canvas.rotate(-0.4);
    canvas.drawOval(
        Rect.fromCenter(center: Offset.zero, width: w, height: h * 0.4), ring);
    canvas.restore();
    final c = Offset(w / 2, h / 2);
    final r = h * 0.46;
    final star = Path()
      ..moveTo(c.dx, c.dy - r)
      ..quadraticBezierTo(c.dx, c.dy, c.dx + r, c.dy)
      ..quadraticBezierTo(c.dx, c.dy, c.dx, c.dy + r)
      ..quadraticBezierTo(c.dx, c.dy, c.dx - r, c.dy)
      ..quadraticBezierTo(c.dx, c.dy, c.dx, c.dy - r);
    canvas.drawPath(star, Paint()..color = cream);
  }

  @override
  bool shouldRepaint(StarLogo old) => false;
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final address = TextEditingController();
  final token = TextEditingController();
  final request = TextEditingController();
  final chat = <MapEntry<bool, String>>[];
  bool busy = false;

  @override
  void initState() {
    super.initState();
    load();
  }

  Future<void> load() async {
    final saved = await SharedPreferences.getInstance();
    address.text = saved.getString('address') ?? '';
    token.text = saved.getString('token') ?? '';
  }

  Future<void> save() async {
    final saved = await SharedPreferences.getInstance();
    await saved.setString('address', address.text.trim());
    await saved.setString('token', token.text.trim());
  }

  Future<void> send(String text) async {
    if (busy || text.trim().isEmpty) return;
    request.clear();
    setState(() {
      busy = true;
      chat.insert(0, MapEntry(true, text.trim()));
    });
    String answer;
    try {
      final response = await http
          .post(
            Uri.parse('${address.text.trim()}/ask'),
            headers: {
              'Content-Type': 'application/json',
              'X-Agent-Token': token.text.trim(),
            },
            body: jsonEncode({'request': text.trim()}),
          )
          .timeout(const Duration(seconds: 90));
      final data = jsonDecode(response.body);
      answer = response.statusCode == 200
          ? '${data['answer']}'
          : 'Error ${response.statusCode}: ${data['detail']}';
    } catch (error) {
      answer = 'Could not reach the laptop. Check Settings and the server.';
    }
    if (!mounted) return;
    setState(() {
      busy = false;
      chat.insert(0, MapEntry(false, answer));
    });
  }

  void settings() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (context) => Padding(
        padding: EdgeInsets.fromLTRB(
            20, 20, 20, MediaQuery.of(context).viewInsets.bottom + 20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: address,
              decoration: const InputDecoration(
                  labelText: 'Laptop address', hintText: 'http://100.x.x.x:8000'),
            ),
            TextField(
              controller: token,
              obscureText: true,
              decoration: const InputDecoration(labelText: 'Token'),
            ),
            const SizedBox(height: 16),
            FilledButton(
              onPressed: () {
                save();
                Navigator.pop(context);
              },
              child: const Text('Save'),
            ),
          ],
        ),
      ),
    );
  }

  Widget logo(double size) =>
      CustomPaint(size: Size(size, size * 0.7), painter: StarLogo());

  Widget welcome() {
    return Center(
      child: SingleChildScrollView(
        child: Column(
          children: [
            logo(230),
            const SizedBox(height: 28),
            const Text('Hello, Divyansha',
                style: TextStyle(color: cream, fontSize: 30)),
            const SizedBox(height: 8),
            const Text('What would you like RYN to do today?',
                style: TextStyle(color: grey, fontSize: 15)),
          ],
        ),
      ),
    );
  }

  Widget messages() {
    return ListView.builder(
      reverse: true,
      padding: const EdgeInsets.all(16),
      itemCount: chat.length,
      itemBuilder: (context, i) {
        final mine = chat[i].key;
        return Align(
          alignment: mine ? Alignment.centerRight : Alignment.centerLeft,
          child: Container(
            constraints: const BoxConstraints(maxWidth: 280),
            margin: const EdgeInsets.symmetric(vertical: 6),
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: mine ? cream : panel,
              borderRadius: BorderRadius.circular(18),
            ),
            child: SelectableText(chat[i].value,
                style: TextStyle(color: mine ? black : cream)),
          ),
        );
      },
    );
  }

  Widget chip(String label, String command) => Padding(
        padding: const EdgeInsets.only(right: 8),
        child: ActionChip(
          label: Text(label),
          shape: const StadiumBorder(),
          onPressed: () => send(command),
        ),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: black,
        title: const Text('R Y N',
            style: TextStyle(color: cream, letterSpacing: 4)),
        actions: [
          IconButton(
              tooltip: 'Settings',
              onPressed: settings,
              icon: const Icon(Icons.settings_outlined)),
        ],
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(child: chat.isEmpty ? welcome() : messages()),
            if (busy) const LinearProgressIndicator(minHeight: 2),
            SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Row(children: [
                chip('Git status', 'show git status'),
                chip('VS Code', 'open VS Code'),
                chip('Calculator', 'open calculator'),
                chip('Downloads', 'open Downloads folder'),
              ]),
            ),
            Padding(
              padding: const EdgeInsets.all(16),
              child: TextField(
                controller: request,
                onSubmitted: send,
                decoration: InputDecoration(
                  hintText: 'Ask RYN anything...',
                  filled: true,
                  fillColor: panel,
                  border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(30),
                      borderSide: BorderSide.none),
                  suffixIcon: IconButton(
                    tooltip: 'Send',
                    onPressed: () => send(request.text),
                    icon: const Icon(Icons.arrow_upward, color: cream),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
