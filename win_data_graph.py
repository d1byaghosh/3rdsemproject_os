
import pandas as pd
import matplotlib.pyplot as plt
import io
import os

# ==========================================
# 1. CSV DATA
# ==========================================

csv_data =  """ID,Phase,Sub_Phase,Process_or_Component,Description,Depends_On,Min_Time_Sec,Max_Time_Sec,Typical_Time_Sec,Execution_Mode,Required_or_Optional
1,Firmware,Power_On,CPU_Reset,CPU begins execution from firmware reset vector,None,0.01,0.10,0.03,Sequential,Required
2,Firmware,POST,POST,Power On Self Test and hardware checks,CPU_Reset,0.20,3.00,1.00,Sequential,Required
3,Firmware,Hardware_Init,Memory_Initialization,Initialize and train RAM,POST,0.20,3.00,1.00,Sequential,Required
4,Firmware,Hardware_Init,PCIe_Enumeration,Detect PCIe hardware devices,POST,0.10,1.00,0.30,Sequential,Required
5,Firmware,Hardware_Init,Storage_Detection,Detect SSD and boot storage,POST,0.10,1.00,0.30,Sequential,Required
6,Firmware,Boot_Selection,UEFI_Boot_Manager,Select boot entry and boot device,Storage_Detection,0.10,1.00,0.30,Sequential,Required
7,Bootloader,GRUB_Load,GRUB_Core,Load GRUB bootloader,UEFI_Boot_Manager,0.05,0.50,0.15,Sequential,Required
8,Bootloader,GRUB_Config,GRUB_Config_Read,Read grub.cfg and boot menu,GRUB_Core,0.05,0.50,0.15,Sequential,Required
9,Bootloader,Kernel_Load,Kernel_Image_Load,Load vmlinuz kernel image,GRUB_Config_Read,0.10,1.00,0.30,Sequential,Required
10,Bootloader,Initramfs_Load,Initramfs_Image_Load,Load initramfs image,GRUB_Config_Read,0.10,1.50,0.50,Sequential,Required
11,Kernel,Early_Boot,Kernel_Decompression,Decompress Linux kernel,Kernel_Image_Load,0.05,0.50,0.15,Sequential,Required
12,Kernel,Early_Boot,CPU_Initialization,Initialize CPU architecture and features,Kernel_Decompression,0.05,0.50,0.15,Sequential,Required
13,Kernel,Memory,Memory_Management,Initialize physical and virtual memory,CPU_Initialization,0.05,0.50,0.15,Sequential,Required
14,Kernel,Memory,Page_Table_Setup,Configure memory mappings,Memory_Management,0.02,0.20,0.05,Sequential,Required
15,Kernel,Hardware,ACPI_Initialization,Initialize ACPI power and hardware interfaces,CPU_Initialization,0.05,0.50,0.15,Parallel,Required
16,Kernel,Hardware,PCI_Device_Initialization,Enumerate PCI devices,ACPI_Initialization,0.10,1.00,0.30,Parallel,Required
17,Kernel,Hardware,USB_Controller_Init,Initialize USB controllers,PCI_Device_Initialization,0.05,1.00,0.30,Parallel,Required
18,Kernel,Hardware,Graphics_Driver_Init,Initialize graphics driver,PCI_Device_Initialization,0.10,2.00,0.50,Parallel,Required
19,Kernel,Storage,Storage_Driver_Init,Initialize NVMe SATA or other storage drivers,PCI_Device_Initialization,0.05,1.00,0.30,Parallel,Required
20,Kernel,Storage,Block_Device_Init,Initialize block devices,Storage_Driver_Init,0.05,0.50,0.15,Sequential,Required
21,Initramfs,Early_Userspace,Initramfs_Unpack,Unpack initial RAM filesystem,Initramfs_Image_Load,0.05,0.50,0.15,Sequential,Required
22,Initramfs,Early_Userspace,Initramfs_Init,Execute initial init process,Initramfs_Unpack,0.05,0.30,0.10,Sequential,Required
23,Initramfs,Drivers,Module_Loading,Load required kernel modules,Initramfs_Init,0.10,1.50,0.40,Parallel,Required
24,Initramfs,Storage,Storage_Discovery,Locate root filesystem device,Module_Loading,0.10,2.00,0.50,Sequential,Required
25,Initramfs,Storage,Filesystem_Detection,Identify filesystem type,Storage_Discovery,0.05,0.50,0.15,Sequential,Required
26,Initramfs,Storage,Cryptsetup,Unlock encrypted root if configured,Storage_Discovery,0.20,5.00,0.00,Conditional,Optional
27,Initramfs,Root_Mount,Root_Filesystem_Mount,Mount actual root filesystem,Filesystem_Detection,0.10,1.00,0.30,Sequential,Required
28,Kernel,Userspace_Transition,Switch_Root,Switch from initramfs to actual root,Root_Filesystem_Mount,0.05,0.30,0.10,Sequential,Required
29,Systemd,Initialization,systemd_PID1,Start systemd as first userspace process,Switch_Root,0.02,0.20,0.05,Sequential,Required
30,Systemd,Configuration,Unit_Configuration,Load service and target dependencies,systemd_PID1,0.05,0.50,0.15,Sequential,Required
31,Systemd,Device_Management,systemd_udevd,Manage device events,systemd_PID1,0.10,1.50,0.40,Parallel,Required
32,Systemd,Logging,systemd_journald,Initialize system journal,systemd_PID1,0.05,0.50,0.15,Parallel,Required
33,Systemd,Logging,rsyslog,Initialize traditional logging,systemd_PID1,0.10,1.00,0.30,Conditional,Optional
34,Systemd,Device_Management,systemd_udev_trigger,Trigger device discovery events,systemd_udevd,0.10,1.50,0.40,Parallel,Required
35,Systemd,Filesystem,systemd_remount_fs,Remount root filesystem with final options,systemd_PID1,0.05,0.50,0.15,Parallel,Required
36,Systemd,Filesystem,systemd_fstab_generator,Generate mount units from fstab,systemd_PID1,0.02,0.20,0.05,Sequential,Required
37,Systemd,Filesystem,Local_FS_Target,Mount local filesystems,systemd_remount_fs,0.10,3.00,0.50,Parallel,Required
38,Systemd,Swap,Swap_Activation,Activate configured swap devices,Local_FS_Target,0.05,1.00,0.20,Parallel,Conditional
39,Systemd,Security,AppArmor,Load security profiles,systemd_PID1,0.10,1.00,0.30,Parallel,Required
40,Systemd,Security,polkitd,Start privilege authorization service,systemd_PID1,0.10,1.00,0.30,Parallel,Optional
41,Systemd,IPC,dbus,Start system message bus,systemd_PID1,0.05,0.50,0.15,Parallel,Required
42,Systemd,Login,systemd_logind,Manage user login sessions,dbus,0.05,0.50,0.15,Parallel,Required
43,Systemd,Networking,NetworkManager,Start network management service,systemd_PID1,0.20,3.00,0.80,Parallel,Optional
44,Systemd,Networking,Network_Interface_Init,Configure network interfaces,NetworkManager,0.20,5.00,1.00,Parallel,Optional
45,Systemd,Networking,DHCP_Client,Obtain DHCP configuration,Network_Interface_Init,0.50,8.00,2.00,Parallel,Conditional
46,Systemd,Networking,Network_Online_Target,Wait for network connectivity if required,NetworkManager,0.00,10.00,0.00,Conditional,Optional
47,Systemd,Scheduling,cron,Start scheduled task daemon,systemd_PID1,0.05,0.50,0.15,Parallel,Optional
48,Systemd,Storage,udisksd,Start disk management service,dbus,0.10,1.00,0.30,Parallel,Optional
49,Systemd,Printing,cupsd,Start printing service,systemd_PID1,0.10,1.00,0.30,Parallel,Optional
50,Systemd,Bluetooth,bluetoothd,Start Bluetooth service,systemd_PID1,0.10,1.00,0.30,Parallel,Optional
51,Systemd,Modem,ModemManager,Start modem management service,systemd_PID1,0.10,2.00,0.40,Parallel,Optional
52,Systemd,Remote_Access,sshd,Start SSH server if enabled,systemd_PID1,0.10,1.00,0.30,Parallel,Optional
53,Systemd,Target,sysinit_target,Complete basic system initialization,Required_System_Services,0.10,1.00,0.30,Sequential,Required
54,Systemd,Target,multi_user_target,Start multi-user system services,sysinit_target,0.10,1.00,0.30,Sequential,Required
55,Graphics,Display_Manager,GDM3,Start GNOME display manager,multi_user_target,0.50,3.00,1.20,Parallel,Required
56,Graphics,Display_Server,Display_Server_Init,Initialize Wayland or Xorg session,GDM3,0.20,2.00,0.70,Sequential,Required
57,Graphics,Login,Greeter_Startup,Initialize graphical login screen,Display_Server_Init,0.30,2.00,0.80,Sequential,Required
58,User_Session,Authentication,User_Authentication,Authenticate user credentials,Greeter_Startup,0.20,2.00,0.50,Sequential,Required
59,User_Session,Session_Init,systemd_User,Start user systemd manager,User_Authentication,0.10,1.00,0.30,Sequential,Required
60,User_Session,Desktop,GNOME_Shell,Initialize GNOME desktop shell,systemd_User,0.50,4.00,1.50,Parallel,Required
61,User_Session,Audio,PipeWire,Start audio server,systemd_User,0.10,1.00,0.30,Parallel,Optional
62,User_Session,Audio,WirePlumber,Manage audio devices and routing,PipeWire,0.10,0.50,0.20,Sequential,Optional
63,User_Session,Desktop,GNOME_Settings_Daemon,Initialize desktop settings and hardware integration,systemd_User,0.20,2.00,0.70,Parallel,Required
64,User_Session,Desktop,Desktop_Background,Load desktop background and shell extensions,GNOME_Shell,0.10,1.00,0.30,Parallel,Optional
65,User_Session,Startup,Autostart_Applications,Launch user startup applications,systemd_User,0.20,5.00,1.00,Parallel,Optional
66,User_Session,Desktop,Desktop_Ready,Desktop becomes usable and responsive,GNOME_Shell,0.20,2.00,0.70,Final,Required"""

# ==========================================
# 2. LOAD AND CLEAN DATA
# ==========================================

lines = [
    line for line in csv_data.strip().splitlines()
    if len(line.split(",")) == 5
]

df = pd.read_csv(io.StringIO("\n".join(lines)))

df["CPUSeconds"] = pd.to_numeric(
    df["CPUSeconds"], errors="coerce"
)

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

df = df.dropna(subset=["Date", "CPUSeconds"])

# ==========================================
# 3. SELECT SNAPSHOTS AUTOMATICALLY
# ==========================================

snapshots = sorted(df["Date"].unique())

if len(snapshots) < 2:
    raise ValueError("At least two snapshots are required.")

snap1 = df[df["Date"] == snapshots[0]]
snap2 = df[df["Date"] == snapshots[1]]

# ==========================================
# 4. PROCESS-WISE CPU COMPARISON
# ==========================================

by_proc_1 = (
    snap1.groupby("ProcessName")["CPUSeconds"]
    .sum()
)

by_proc_2 = (
    snap2.groupby("ProcessName")["CPUSeconds"]
    .sum()
)

comp = pd.DataFrame({
    "Snapshot 1": by_proc_1,
    "Snapshot 2": by_proc_2
}).fillna(0)

comp["Delta"] = comp["Snapshot 2"] - comp["Snapshot 1"]

comp = comp.sort_values(
    "Snapshot 2", ascending=False
)

print("\nTOP 10 PROCESSES BY CPU TIME")
print(comp.head(10).round(2).to_string())

# ==========================================
# 5. TOP 10 INDIVIDUAL PIDS
# ==========================================

print("\nTOP 10 INDIVIDUAL PIDS")

top_pids = snap2.sort_values(
    "CPUSeconds", ascending=False
)[["PID", "ProcessName", "CPUSeconds"]].head(10)

print(top_pids.round(2).to_string(index=False))

# ==========================================
# 6. GENERATE GRAPH
# ==========================================

top10 = comp.head(10).sort_values("Snapshot 2")

fig, axes = plt.subplots(
    2, 1, figsize=(13, 10),
    gridspec_kw={"height_ratios": [2, 1]}
)

fig.suptitle(
    "Windows Process CPU Analysis",
    fontsize=17,
    fontweight="bold"
)

# CPU comparison
top10[["Snapshot 1", "Snapshot 2"]].plot(
    kind="barh",
    ax=axes[0],
    color=["#3498db", "#e67e22"],
    width=0.75
)

axes[0].set_title("Top 10 Processes - CPU Time")
axes[0].set_xlabel("CPU Seconds")
axes[0].set_ylabel("Process Name")
axes[0].legend(["21:28 Snapshot", "21:30 Snapshot"])
axes[0].grid(axis="x", linestyle="--", alpha=0.4)

# CPU change
colors = [
    "#27ae60" if value >= 0 else "#e74c3c"
    for value in top10["Delta"]
]

axes[1].barh(
    top10.index,
    top10["Delta"],
    color=colors
)

axes[1].set_title("CPU Time Change Between Snapshots")
axes[1].set_xlabel("CPU Seconds Change")
axes[1].set_ylabel("Process Name")
axes[1].axvline(0, color="black", linewidth=0.8)
axes[1].grid(axis="x", linestyle="--", alpha=0.4)

plt.tight_layout()

# ==========================================
# 7. SAVE GRAPH IN THE SAME FOLDER AS SCRIPT
# ==========================================

output_file = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "ubn_graph.png"
)

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

print("\nGraph successfully saved at:")
print(output_file)

plt.show()