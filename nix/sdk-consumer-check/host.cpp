// The stand-in for the game's host executable. It asks the installed SDK to load a module by
// name, in the geometry of a real installation:
//
//   * the SDK's runtime (librexruntime.so) is in the SDK, *not* beside this executable;
//   * the module is beside this executable, put there by rexglue_configure_module_target;
//   * LD_LIBRARY_PATH is not set.
//
// That is the geometry in which the first Linux build could not find its own module
// (docs/DECISIONS.md F-029, F-030): the runtime handed dlopen() a bare name, and nothing told
// the loader to look beside the executable.
//
//   sdkcheck_host with-module      run from the build folder: the module must load
//   sdkcheck_host without-module   a copy of this executable alone in another folder, with
//                                  the current directory set to the folder that *does* hold
//                                  the module: nothing must load
//
// Exit 0 only if every check of the mode held.

#include <dlfcn.h>

#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <string>
#include <string_view>
#include <system_error>

#include <rex/filesystem.h>
#include <rex/platform/dynlib.h>

namespace {

constexpr const char* kName = "sdkcheck_demo";
constexpr const char* kSymbol = "sdkcheck_demo_answer";

int g_failed = 0;

void Check(bool ok, const std::string& what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  if (!ok) {
    ++g_failed;
  }
}

bool SameFile(const std::filesystem::path& a, const std::filesystem::path& b) {
  std::error_code ec;
  return std::filesystem::equivalent(a, b, ec) && !ec;
}

// The file a function was loaded from, as the loader reports it.
std::filesystem::path FileOf(void* address) {
  Dl_info info{};
  if (!address || dladdr(address, &info) == 0 || !info.dli_fname) {
    return {};
  }
  return info.dli_fname;
}

}  // namespace

int main(int argc, char** argv) {
  const std::string_view mode = argc == 2 ? argv[1] : "";
  if (mode != "with-module" && mode != "without-module") {
    std::fprintf(stderr, "usage: sdkcheck_host with-module | without-module\n");
    return 2;
  }
  using rex::platform::DynamicLibrary;
  using rex::platform::SymbolResolution;

  const std::filesystem::path folder = rex::filesystem::GetExecutableFolder();
  const std::filesystem::path expected = rex::platform::NamedLibraryPath(kName);
  std::printf("executable folder : %s\n", folder.string().c_str());
  std::printf("module expected at: %s\n", expected.string().c_str());

  // The geometry, checked rather than assumed.
  Check(std::getenv("LD_LIBRARY_PATH") == nullptr, "LD_LIBRARY_PATH is not set");
  const std::filesystem::path runtime =
      FileOf(reinterpret_cast<void*>(&rex::platform::NamedLibraryPath));
  std::printf("SDK runtime       : %s\n", runtime.string().c_str());
  Check(!runtime.empty() && !SameFile(runtime.parent_path(), folder),
        "the SDK runtime is not beside the executable: it is in the SDK");
  Check(expected.parent_path() == folder && expected.filename() == "libsdkcheck_demo.so",
        "the module is looked for at <executable folder>/libsdkcheck_demo.so");

  // The call the SDK made before patch 0011, kept here as the control: a bare name handed to
  // Load. It must find nothing in either mode. If it did, this check would not be exercising
  // the defect at all, and passing it would mean nothing.
  DynamicLibrary bare;
  Check(!bare.Load(std::filesystem::path(kName), SymbolResolution::kImmediate),
        "control: the bare name, as the SDK passed it before 0011, loads nothing");

  DynamicLibrary library;
  const bool loaded = library.LoadNamed(kName, SymbolResolution::kImmediate);
  std::error_code ec;
  if (mode == "with-module") {
    Check(std::filesystem::exists(expected, ec), "the module is beside the executable");
    Check(loaded, "LoadNamed loads it");
    using AnswerFn = int (*)();
    auto answer = library.GetSymbol<AnswerFn>(kSymbol);
    Check(answer != nullptr && answer() == 2010, "its code runs");
    Check(SameFile(FileOf(library.GetRawSymbol(kSymbol)), expected),
          "the loader reports the file it opened as the one beside the executable");
  } else {
    Check(!std::filesystem::exists(expected, ec), "no module is beside this copy of the executable");
    Check(std::filesystem::exists(std::filesystem::current_path(ec) / "libsdkcheck_demo.so", ec),
          "the current directory does hold the module");
    Check(!loaded, "LoadNamed loads nothing: the current directory is not searched");
  }

  if (g_failed != 0) {
    std::printf("%d check(s) failed in '%s'\n", g_failed, argv[1]);
    return 1;
  }
  std::printf("every check of '%s' held\n", argv[1]);
  return 0;
}
