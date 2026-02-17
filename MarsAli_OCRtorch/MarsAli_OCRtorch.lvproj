<?xml version='1.0' encoding='UTF-8'?>
<Project Type="Project" LVVersion="25008000">
	<Property Name="NI.LV.All.SaveVersion" Type="Str">25.0</Property>
	<Property Name="NI.LV.All.SourceOnly" Type="Bool">true</Property>
	<Item Name="My Computer" Type="My Computer">
		<Property Name="NI.SortType" Type="Int">3</Property>
		<Property Name="server.app.propertiesEnabled" Type="Bool">true</Property>
		<Property Name="server.control.propertiesEnabled" Type="Bool">true</Property>
		<Property Name="server.tcp.enabled" Type="Bool">false</Property>
		<Property Name="server.tcp.port" Type="Int">0</Property>
		<Property Name="server.tcp.serviceName" Type="Str">My Computer/VI Server</Property>
		<Property Name="server.tcp.serviceName.default" Type="Str">My Computer/VI Server</Property>
		<Property Name="server.vi.callsEnabled" Type="Bool">true</Property>
		<Property Name="server.vi.propertiesEnabled" Type="Bool">true</Property>
		<Property Name="specify.custom.address" Type="Bool">false</Property>
		<Item Name="Example" Type="Folder">
			<Item Name="MarsSpill_torch.vi" Type="VI" URL="../MarsSpill_torch.vi"/>
			<Item Name="MarsAli_OCRtorch_binary to LV.vi" Type="VI" URL="../MarsAli_OCRtorch_binary to LV.vi"/>
		</Item>
		<Item Name="SubVI" Type="Folder" URL="../SubVI">
			<Property Name="NI.DISK" Type="Bool">true</Property>
		</Item>
		<Item Name="Models" Type="Folder" URL="../Models">
			<Property Name="NI.DISK" Type="Bool">true</Property>
		</Item>
		<Item Name="MarsAli_OCRtorch - Combined.vi" Type="VI" URL="../MarsAli_OCRtorch - Combined.vi"/>
		<Item Name="Producer Consumer 1 Test.vi" Type="VI" URL="../Testing/Producer Consumer 1 Test.vi"/>
		<Item Name="Producer Sender Test.vi" Type="VI" URL="../Testing/Producer Sender Test.vi"/>
		<Item Name="Dependencies" Type="Dependencies"/>
		<Item Name="Build Specifications" Type="Build"/>
	</Item>
</Project>
