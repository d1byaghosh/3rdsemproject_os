
import pandas as pd
import io
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. UBUNTU LINUX BOOT PROCESS DATA
# ==========================================

data = """ID,Phase,Sub_Phase,Process_or_Component,Description,Depends_On,Min_Time_Sec,Max_Time_Sec,Typical_Time_Sec,Execution_Mode,Required_or_Optional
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
# 2. CREATE DATAFRAME
# ==========================================

df = pd.read_csv(io.StringIO(data))

phase_order = [
    "Firmware",
    "Bootloader",
    "Kernel",
    "Initramfs",
    "Systemd",
    "Graphics",
    "User_Session"
]

# ==========================================
# 3. CALCULATE BOOT TIME BY PHASE
# ==========================================

grp = (
    df.groupby("Phase")[
        ["Min_Time_Sec", "Typical_Time_Sec", "Max_Time_Sec"]
    ]
    .sum()
    .reindex(phase_order)
    .round(2)
)

print("\n========== UBUNTU BOOT TIME ANALYSIS ==========")

print("\nBoot Time by Phase:")
print(grp.to_string())

print("\nTotal Sum of Step Times:")
print(grp.sum().round(2).to_dict())

# ==========================================
# 4. TOP 8 SLOWEST BOOT COMPONENTS
# ==========================================

print("\n========== TOP 8 SLOWEST COMPONENTS ==========")

top8 = df.sort_values(
    "Typical_Time_Sec",
    ascending=False
).head(8)

print(
    top8[
        [
            "ID",
            "Phase",
            "Process_or_Component",
            "Typical_Time_Sec",
            "Max_Time_Sec"
        ]
    ].to_string(index=False)
)

# ==========================================
# 5. GENERATE GRAPH
# ==========================================

fig, ax = plt.subplots(figsize=(15, 9))

x = list(range(len(grp)))
width = 0.25

# Minimum time
ax.bar(
    [i - width for i in x],
    grp["Min_Time_Sec"],
    width,
    label="Minimum Time",
    color="#2ecc71"
)

# Typical time
ax.bar(
    x,
    grp["Typical_Time_Sec"],
    width,
    label="Typical Time",
    color="#3498db"
)

# Maximum time
ax.bar(
    [i + width for i in x],
    grp["Max_Time_Sec"],
    width,
    label="Maximum Time",
    color="#e74c3c"
)

# ==========================================
# 6. GRAPH DESIGN
# ==========================================

ax.set_title(
    "Ubuntu Linux Boot Process - Time Analysis",
    fontsize=18,
    fontweight="bold",
    pad=20
)

ax.set_xlabel(
    "Boot Phases",
    fontsize=13,
    fontweight="bold"
)

ax.set_ylabel(
    "Time (Seconds)",
    fontsize=13,
    fontweight="bold"
)

ax.set_xticks(x)

ax.set_xticklabels(
    grp.index,
    rotation=25,
    ha="right",
    fontsize=10
)

ax.legend(
    fontsize=11,
    loc="upper right"
)

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.4
)

ax.set_axisbelow(True)

# Add value labels to typical-time bars
for i, value in enumerate(grp["Typical_Time_Sec"]):
    ax.text(
        i,
        value + 0.1,
        str(round(value, 2)),
        ha="center",
        va="bottom",
        fontsize=9
    )

plt.tight_layout()

# ==========================================
# 7. SAVE PNG IN SAME DIRECTORY
# ==========================================

try:
    output_dir = Path(__file__).resolve().parent
except NameError:
    output_dir = Path.cwd()

output_file = output_dir / "ubn_graph.png"

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

print("\n==========================================")
print("GRAPH GENERATED SUCCESSFULLY!")
print("==========================================")
print(f"\nSaved PNG location:\n{output_file}")

# ==========================================
# 8. DISPLAY GRAPH
# ==========================================

plt.show()

plt.close()
