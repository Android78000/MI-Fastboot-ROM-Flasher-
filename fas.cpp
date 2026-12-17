#include <unistd.h>
#include <sys/wait.h>
#include <sstream>
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <chrono>
#include <filesystem>

namespace fs = std::filesystem;
using namespace std;

const string R = "\033[91m";
const string G = "\033[92m";
const string Y = "\033[93m";
const string C = "\033[96m";
const string END = "\033[0m";
const string SPINNER = "|/-\\";

string exec_cmd(const string& cmd) {
    string result = "";
    FILE* pipe = popen((cmd + " 2>&1").c_str(), "r");
    if (!pipe) return "FAILED";
    char buffer[256];
    while (fgets(buffer, sizeof(buffer), pipe) != nullptr) {
        result += buffer;
    }
    pclose(pipe);
    return result;
}

void show_spinner(const string& msg) {
    for (char ch : SPINNER) {
        cout << "\r" << Y << msg << " " << ch << END << flush;
        this_thread::sleep_for(chrono::milliseconds(150));
    }
    cout << "\r\033[K" << flush;
}

string trim(const string& s) {
    size_t first = s.find_first_not_of(" \t\r\n");
    if (first == string::npos) return "";
    size_t last = s.find_last_not_of(" \t\r\n");
    return s.substr(first, (last - first + 1));
}

void ask_reboot() {
    while (true) {
        cout << "\nDo you want to reboot your device (y or n): ";
        string reboot;
        getline(cin, reboot);
        reboot = trim(reboot);

        if (reboot == "y" || reboot == "Y") {
            show_spinner("Rebooting device...");
            string out = exec_cmd("fastboot reboot");
            if (out.find("FAILED") == string::npos) {
                cout << "\n" << G << "Rebooted device successfully!" << END << "\n";
                exit(0);
            } else {
                cout << "\n" << R << "Rebooting device failed:\n" << out << END << "\n";
                exit(0);
            }
        } else if (reboot == "n" || reboot == "N") {
            cout << "\nExiting....\n";
            exit(0);
        } else {
            cout << R << "Invalid option selected, please select y or n." << END << "\n";
        }
    }
}
void flash_image(const string& partition, const string& layout) {
    cout << "\nEnter " << partition << " image path: ";
    string img_path;
    getline(cin, img_path);
    img_path = trim(img_path);

    if (!fs::exists(img_path)) {
        cout << R << partition << " image not found in " << img_path << END << "\n";
        exit(0);
    }

    cout << G << partition << " image found! Flashing will begin now." << END << "\n";
    string prefix = (partition == "vbmeta") 
        ? "fastboot --disable-verity --disable-verification flash " 
        : "fastboot flash ";

    if (layout == "a_only") {
        show_spinner("Flashing " + partition + " image....");
        string out = exec_cmd(prefix + partition + " \"" + img_path + "\"");
        if (out.find("FAILED") == string::npos) {
            cout << "\n" << G << partition << " image flashing successful." << END << "\n";
            ask_reboot();
        } else {
            cout << "\n" << R << partition << " image flashing failed:\n" << out << END << "\n";
            exit(0);
        }
    } else if (layout == "a/b") {
        cout << "Do you want to flash " << partition << " on both slots? (y or n): ";
        string slot_choice;
        getline(cin, slot_choice);
        slot_choice = trim(slot_choice);

        if (slot_choice == "y" || slot_choice == "Y") {
            show_spinner("Flashing " + partition + " image on both slots....");
            string out_a = exec_cmd(prefix + partition + "_a \"" + img_path + "\"");
            string out_b = exec_cmd(prefix + partition + "_b \"" + img_path + "\"");
            if (out_a.find("FAILED") == string::npos && out_b.find("FAILED") == string::npos) {
                cout << "\n" << G << partition << " image flashing on both slots successful." << END << "\n";
                ask_reboot();
            } else {
                cout << "\n" << R << partition << " image flash failed:\n" << out_a << "\n" << out_b << END << "\n";
                exit(0);
            }
        } else if (slot_choice == "n" || slot_choice == "N") {
            cout << "In which slot do you want to flash? (a or b): ";
            string which_slot;
            getline(cin, which_slot);
            which_slot = trim(which_slot);

            if (which_slot == "a" || which_slot == "b") {
                show_spinner("Flashing " + partition + " image on slot _" + which_slot + "....");
                string out = exec_cmd(prefix + partition + "_" + which_slot + " \"" + img_path + "\"");
                if (out.find("FAILED") == string::npos) {
                    cout << "\n" << G << partition << " image flashing on slot _" << which_slot << " successful." << END << "\n";
                    ask_reboot();
                } else {
                    cout << "\n" << R << partition << " image flashing failed:\n" << out << END << "\n";
                    exit(0);
                }
            }
        }
    }
}
void replace_all(string& str, const string& from, const string& to) {
    size_t pos = 0;
    while ((pos = str.find(from, pos)) != string::npos) {
        str.replace(pos, from.length(), to);
        pos += to.length();
    }
}

vector<string> read_script(const string& script_path, const string& rom_dir) {
    vector<string> commands;
    ifstream file(script_path);
    string line;
    while (getline(file, line)) {
        line = trim(line);
        if (line.rfind("fastboot", 0) == 0 && 
           (line.find("flash ") != string::npos || line.find("erase ") != string::npos || 
            line.find("set_active ") != string::npos || line.find("oem lock") != string::npos)) {
            replace_all(line, "$*", "");
            replace_all(line, "`dirname $0`", rom_dir);
            replace_all(line, "|| exit 1", "");
            commands.push_back(trim(line));
        }
    }
    return commands;
}


int run_direct(const string& cmd) {
    istringstream iss(cmd);
    vector<string> tokens;
    string token;
    while (iss >> token) tokens.push_back(token);
    if (tokens.empty()) return 0;
    vector<char*> args;
    for (auto& t : tokens) args.push_back(const_cast<char*>(t.c_str()));
    args.push_back(nullptr);
    pid_t pid = fork();
    if (pid == 0) {
        execvp(args[0], args.data());
        _exit(127);
    } else if (pid > 0) {
        int status;
        waitpid(pid, &status, 0);
        return WIFEXITED(status) ? WEXITSTATUS(status) : -1;
    }
    return -1;
}

void flash_all() {
    cout << "\n" << C << "1. Flash all and wipe userdata." << END << "\n";
    cout << C << "2. Flash all without wiping userdata." << END << "\n";
    cout << R << "3. Flash all and lock bootloader. Wrong region ROMs can brick your device!" << END << "\n";
    cout << "Enter your choice (1-3): ";
    string choice;
    getline(cin, choice);
    choice = trim(choice);

    cout << "\nEnter extracted ROM directory's path here: ";
    string rom_dir;
    getline(cin, rom_dir);
    rom_dir = trim(rom_dir);

    if (!fs::exists(rom_dir)) {
        cout << R << rom_dir << " not found! Aborting..." << END << "\n";
        exit(0);
    }

    string script_name;
    if (choice == "1") script_name = "flash_all.sh";
    else if (choice == "2") script_name = "flash_all_except_data_storage.sh";
    else if (choice == "3") {
        cout << R << "Are you 100% sure you want to LOCK bootloader? (y/n): " << END;
        string confirm;
        getline(cin, confirm);
        if (trim(confirm) != "y") {
            cout << "Cancelled!\n";
            return;
        }
        script_name = "flash_all_lock.sh";
    } else {
        cout << R << "Invalid choice!" << END << "\n";
        return;
    }

    string script_path = (fs::path(rom_dir) / script_name).string();
    if (!fs::exists(script_path)) {
        cout << R << script_name << " not found inside " << rom_dir << "!" << END << "\n";
        return;
    }

    vector<string> commands = read_script(script_path, rom_dir);
    cout << "\n" << G << "Found " << commands.size() << " commands! Starting Full ROM Flash..." << END << "\n";

    for (const string& cmd : commands) {
        cout << Y << "Running: " << cmd << END << "\n";
        int ret = run_direct(cmd);
        if (ret != 0) {
            cout << R << "Flashing Failed at command: " << cmd << END << "\n";
            exit(0);
        }
    }

    cout << "\n" << G << "Full ROM Flashed Successfully!" << END << "\n";
    ask_reboot();
}

int main() {
    ios::sync_with_stdio(false);
    while (true) {
        string dev = exec_cmd("fastboot devices");
        if (dev.find("fastboot") != string::npos) {
            cout << "\r\033[K" << G << "[+] Device connected!" << END << "\n";
            break;
        }
        for (char ch : SPINNER) {
            cout << "\r" << C << "Waiting for device... " << ch << END << flush;
            this_thread::sleep_for(chrono::milliseconds(150));
        }
    }

    show_spinner("Getting product....");
    string prod = exec_cmd("fastboot getvar product");
    replace_all(prod, "product:", "");
    size_t fin = prod.find("Finished.");
    if (fin != string::npos) prod = prod.substr(0, fin);
    cout << C << "[*] Product Connected: " << trim(prod) << END << "\n";

    show_spinner("Checking Bootloader Status...");
    string unlock = exec_cmd("fastboot getvar unlocked");
    if (unlock.find("yes") != string::npos) {
        cout << G << "[+] Device's Bootloader is already unlocked!" << END << "\n";
    } else {
        cout << R << "[X] Device's Bootloader is locked. Please unlock it first." << END << "\n";
        return 0;
    }

    show_spinner("Checking slot....");
    string slot = exec_cmd("fastboot getvar current-slot");
    string layout = (slot.find("current-slot: a") != string::npos || slot.find("current-slot: b") != string::npos) ? "a/b" : "a_only";
    cout << (layout == "a/b" ? "A/B Device Detected!\n" : "A-only Device Detected!\n");

    while (true) {
        cout << "\n" << C << "1. Flash Boot Image" << END << "\n";
        cout << C << "2. Flash Init_Boot Image" << END << "\n";
        cout << C << "3. Flash Recovery Image" << END << "\n";
        cout << C << "4. Flash VBMeta Image (Disable Verity)" << END << "\n";
        cout << Y << "5. Flash All" << END << "\n";
        cout << R << "6. Exit" << END << "\n";

        cout << "\nEnter your choice (1-6): ";
        string choice;
        getline(cin, choice);
        choice = trim(choice);

        if (choice == "1") flash_image("boot", layout);
        else if (choice == "2") flash_image("init_boot", layout);
        else if (choice == "3") flash_image("recovery", layout);
        else if (choice == "4") flash_image("vbmeta", layout);
        else if (choice == "5") flash_all();
        else if (choice == "6") {
            cout << "Exiting....\n";
            return 0;
        } else {
            cout << R << "Invalid choice! Please select 1 to 6." << END << "\n";
        }
    }
    return 0;
}
