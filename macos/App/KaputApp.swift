import AppKit
import Foundation

final class KaputDelegate: NSObject, NSApplicationDelegate {
    var window: NSWindow!
    var target = NSTextField(string: "")
    var ports = NSTextField(string: "22,80,443")
    var text = NSTextField(string: "")
    var output = NSTextView()
    var busy = false
    let bg = NSColor(calibratedRed: 0.035, green: 0.055, blue: 0.09, alpha: 1)
    let mint = NSColor(calibratedRed: 0.32, green: 0.96, blue: 0.72, alpha: 1)

    func applicationDidFinishLaunching(_ notification: Notification) { showWelcomeIfNeeded() }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
    func configURL() -> URL { FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".config/kaput/settings.conf") }
    func savedTarget() -> String { (try? String(contentsOf: configURL(), encoding: .utf8))?.components(separatedBy: .newlines).first(where: {$0.hasPrefix("default_target=")}).map { String($0.dropFirst("default_target=".count)) } ?? "" }
    func showWelcomeIfNeeded() {
        if !UserDefaults.standard.bool(forKey: "kaput.didSetup") { welcome(); return }
        dashboard()
    }
    func baseWindow(title: String, size: NSSize) -> NSWindow {
        let w = NSWindow(contentRect: NSRect(origin: .zero, size: size), styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        w.title = title; w.center(); w.backgroundColor = bg; w.isReleasedWhenClosed = false; window = w; return w
    }
    func label(_ value: String, size: CGFloat, color: NSColor = .white, weight: NSFont.Weight = .regular) -> NSTextField {
        let f = NSTextField(labelWithString: value); f.font = .systemFont(ofSize: size, weight: weight); f.textColor = color; return f
    }
    func field(_ placeholder: String, value: String = "") -> NSTextField {
        let f = NSTextField(string: value); f.placeholderString = placeholder; f.font = .monospacedSystemFont(ofSize: 12, weight: .regular); f.textColor = .white; f.backgroundColor = NSColor.white.withAlphaComponent(0.07); f.isBordered = false; f.focusRingType = .none; f.wantsLayer = true; f.layer?.cornerRadius = 8; f.layer?.borderWidth = 1; f.layer?.borderColor = NSColor.white.withAlphaComponent(0.13).cgColor; return f
    }
    func button(_ title: String, action: Selector) -> NSButton {
        let b = NSButton(title: title, target: self, action: action); b.bezelStyle = .rounded; b.font = .systemFont(ofSize: 13, weight: .semibold); b.contentTintColor = bg; b.wantsLayer = true; b.layer?.backgroundColor = mint.cgColor; b.layer?.cornerRadius = 8; return b
    }
    func welcome() {
        let w = baseWindow(title: "Kaput · Welcome", size: NSSize(width: 700, height: 500))
        let root = NSView(); root.wantsLayer = true; root.layer?.backgroundColor = bg.cgColor; w.contentView = root
        let brand = label("◈  K A P U T     /     N A T I V E   E D I T I O N", size: 12, color: mint, weight: .bold)
        let headline = label("Security research,\nwithout the noise.", size: 40, weight: .bold); headline.maximumNumberOfLines = 2
        let sub = label("A fast local toolkit for authorized testing. Set a default target, or leave it blank and choose one each time.", size: 14, color: NSColor.white.withAlphaComponent(0.65)); sub.maximumNumberOfLines = 3
        let prompt = label("DEFAULT TARGET · OPTIONAL", size: 10, color: mint, weight: .bold)
        target = field("example.test or 192.168.1.10")
        let note = label("Use only on systems you own or have permission to assess.", size: 10, color: NSColor.white.withAlphaComponent(0.4))
        let go = button("Enter workspace  →", action: #selector(finishSetup))
        [brand,headline,sub,prompt,target,note,go].forEach { root.addSubview($0); $0.translatesAutoresizingMaskIntoConstraints = false }
        NSLayoutConstraint.activate([
            brand.leadingAnchor.constraint(equalTo: root.leadingAnchor, constant: 48), brand.topAnchor.constraint(equalTo: root.topAnchor, constant: 38),
            headline.leadingAnchor.constraint(equalTo: brand.leadingAnchor), headline.topAnchor.constraint(equalTo: brand.bottomAnchor, constant: 60),
            sub.leadingAnchor.constraint(equalTo: headline.leadingAnchor), sub.topAnchor.constraint(equalTo: headline.bottomAnchor, constant: 15), sub.widthAnchor.constraint(equalToConstant: 490),
            prompt.leadingAnchor.constraint(equalTo: sub.leadingAnchor), prompt.topAnchor.constraint(equalTo: sub.bottomAnchor, constant: 30),
            target.leadingAnchor.constraint(equalTo: prompt.leadingAnchor), target.topAnchor.constraint(equalTo: prompt.bottomAnchor, constant: 9), target.widthAnchor.constraint(equalToConstant: 420), target.heightAnchor.constraint(equalToConstant: 40),
            go.leadingAnchor.constraint(equalTo: target.leadingAnchor), go.topAnchor.constraint(equalTo: target.bottomAnchor, constant: 20), go.widthAnchor.constraint(equalToConstant: 190), go.heightAnchor.constraint(equalToConstant: 38),
            note.leadingAnchor.constraint(equalTo: brand.leadingAnchor), note.bottomAnchor.constraint(equalTo: root.bottomAnchor, constant: -28)
        ]); w.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true)
    }
    @objc func finishSetup() {
        do { let url=configURL();try FileManager.default.createDirectory(at:url.deletingLastPathComponent(),withIntermediateDirectories:true);var s="setup_complete=true\n";let t=target.stringValue.trimmingCharacters(in:.whitespacesAndNewlines);if !t.isEmpty{s += "default_target=\(t)\n"};try s.write(to:url,atomically:true,encoding:.utf8);UserDefaults.standard.set(true,forKey:"kaput.didSetup");dashboard() }
        catch { alert("Could not save setup: \(error.localizedDescription)") }
    }
    func dashboard() {
        let w = baseWindow(title: "Kaput · Research Console", size: NSSize(width: 850, height: 620)); let root=NSView();root.wantsLayer=true;root.layer?.backgroundColor=bg.cgColor;w.contentView=root
        let title=label("◈  K A P U T",size:13,color:mint,weight:.bold);let heading=label("Research console",size:26,weight:.bold);let subtitle=label("Local tools · explicit scope · clear results",size:12,color:NSColor.white.withAlphaComponent(0.5))
        target=field("Target host or IP",value:savedTarget());ports=field("Ports",value:"22,80,443");text=field("Text for SHA-256 / Base64")
        let dns=button("⌁  DNS lookup",action:#selector(dnsAction));let scan=button("⌖  TCP port check",action:#selector(scanAction));let hash=button("#  SHA-256",action:#selector(hashAction));let enc=button("{ }  Base64 encode",action:#selector(encodeAction))
        output=NSTextView();output.isEditable=false;output.font = .monospacedSystemFont(ofSize:12,weight:.regular);output.textColor=NSColor.white.withAlphaComponent(0.85);output.backgroundColor=NSColor.black.withAlphaComponent(0.25);output.string="Choose a tool to begin.";output.textContainerInset=NSSize(width:12,height:12)
        let scroll=NSScrollView();scroll.documentView=output;scroll.hasVerticalScroller=true;scroll.drawsBackground=false
        let safe=label("Only assess systems you own or are explicitly authorized to test.",size:10,color:NSColor.white.withAlphaComponent(0.35))
        let views:[NSView]=[title,heading,subtitle,target,ports,text,dns,scan,hash,enc,scroll,safe];views.forEach{root.addSubview($0);$0.translatesAutoresizingMaskIntoConstraints=false}
        NSLayoutConstraint.activate([
            title.leadingAnchor.constraint(equalTo:root.leadingAnchor,constant:32),title.topAnchor.constraint(equalTo:root.topAnchor,constant:26),
            heading.leadingAnchor.constraint(equalTo:title.leadingAnchor),heading.topAnchor.constraint(equalTo:title.bottomAnchor,constant:25),
            subtitle.leadingAnchor.constraint(equalTo:heading.leadingAnchor),subtitle.topAnchor.constraint(equalTo:heading.bottomAnchor,constant:6),
            target.leadingAnchor.constraint(equalTo:heading.leadingAnchor),target.topAnchor.constraint(equalTo:subtitle.bottomAnchor,constant:22),target.widthAnchor.constraint(equalToConstant:460),target.heightAnchor.constraint(equalToConstant:38),
            ports.leadingAnchor.constraint(equalTo:target.trailingAnchor,constant:10),ports.centerYAnchor.constraint(equalTo:target.centerYAnchor),ports.trailingAnchor.constraint(equalTo:root.trailingAnchor,constant:-32),ports.widthAnchor.constraint(equalToConstant:170),ports.heightAnchor.constraint(equalToConstant:38),
            text.leadingAnchor.constraint(equalTo:target.leadingAnchor),text.topAnchor.constraint(equalTo:target.bottomAnchor,constant:10),text.trailingAnchor.constraint(equalTo:ports.trailingAnchor),text.heightAnchor.constraint(equalToConstant:38),
            dns.leadingAnchor.constraint(equalTo:target.leadingAnchor),dns.topAnchor.constraint(equalTo:text.bottomAnchor,constant:15),dns.widthAnchor.constraint(equalToConstant:180),dns.heightAnchor.constraint(equalToConstant:42),
            scan.leadingAnchor.constraint(equalTo:dns.trailingAnchor,constant:10),scan.centerYAnchor.constraint(equalTo:dns.centerYAnchor),scan.widthAnchor.constraint(equalToConstant:190),scan.heightAnchor.constraint(equalToConstant:42),
            hash.leadingAnchor.constraint(equalTo:target.leadingAnchor),hash.topAnchor.constraint(equalTo:dns.bottomAnchor,constant:10),hash.widthAnchor.constraint(equalToConstant:180),hash.heightAnchor.constraint(equalToConstant:42),
            enc.leadingAnchor.constraint(equalTo:hash.trailingAnchor,constant:10),enc.centerYAnchor.constraint(equalTo:hash.centerYAnchor),enc.widthAnchor.constraint(equalToConstant:190),enc.heightAnchor.constraint(equalToConstant:42),
            scroll.leadingAnchor.constraint(equalTo:target.leadingAnchor),scroll.topAnchor.constraint(equalTo:hash.bottomAnchor,constant:22),scroll.trailingAnchor.constraint(equalTo:ports.trailingAnchor),scroll.bottomAnchor.constraint(equalTo:safe.topAnchor,constant:-12),
            safe.leadingAnchor.constraint(equalTo:target.leadingAnchor),safe.bottomAnchor.constraint(equalTo:root.bottomAnchor,constant:-22)
        ]);w.makeKeyAndOrderFront(nil);NSApp.activate(ignoringOtherApps:true)
    }
    func run(_ args:[String]) { guard let cli=Bundle.main.url(forResource:"kaput-cli",withExtension:nil) else{output.string="Bundled CLI missing.";return};let task=Process();task.executableURL=cli;task.arguments=args;let pipe=Pipe();task.standardOutput=pipe;task.standardError=pipe;do{try task.run();let data=pipe.fileHandleForReading.readDataToEndOfFile();task.waitUntilExit();output.string=String(data:data,encoding:.utf8) ?? "No output."}catch{output.string="Could not start tool: \(error.localizedDescription)"} }
    @objc func dnsAction(){let host=target.stringValue.trimmingCharacters(in:.whitespaces);if host.isEmpty{output.string="Enter a target host or IP."}else{run(["--dns",host])}}
    @objc func scanAction(){let host=target.stringValue.trimmingCharacters(in:.whitespaces);if host.isEmpty{output.string="Enter a target host or IP."}else{run(["--scan",host,ports.stringValue])}}
    @objc func hashAction(){run(["--sha256",text.stringValue])}
    @objc func encodeAction(){run(["--base64",text.stringValue])}
    func alert(_ message:String){let a=NSAlert();a.messageText="Kaput setup";a.informativeText=message;a.runModal()}
}
let app=NSApplication.shared;let delegate=KaputDelegate();app.delegate=delegate;app.setActivationPolicy(.regular);app.run()
